import logging
from typing import List, Dict, Any, Optional
import httpx
from config import settings
from tools.maps_tool import haversine_km

logger = logging.getLogger(__name__)


async def _get_amadeus_token() -> Optional[str]:
    if not settings.AMADEUS_CLIENT_ID or not settings.AMADEUS_CLIENT_SECRET:
        return None
    base = (
        "https://api.amadeus.com"
        if settings.AMADEUS_ENV == "production"
        else "https://test.api.amadeus.com"
    )
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{base}/v1/security/oauth2/token",
                data={
                    "grant_type": "client_credentials",
                    "client_id": settings.AMADEUS_CLIENT_ID,
                    "client_secret": settings.AMADEUS_CLIENT_SECRET,
                },
            )
            if resp.status_code == 200:
                return resp.json().get("access_token")
    except Exception as exc:
        logger.warning("Amadeus auth failed: %s", exc)
    return None


async def fetch_hotels_near_destination(
    destination_name: str,
    latitude: Optional[float],
    longitude: Optional[float],
    accommodation_preference: str = "hotel",
    limit: int = 8,
) -> List[Dict[str, Any]]:
    """
    Search real hotels via Amadeus API (if configured) or OpenStreetMap Overpass API.
    Note: OSM provides real property names, types, and coordinates, while prices and
    ratings are marked unverified/estimated unless returned by Amadeus.
    """
    if latitude is None or longitude is None:
        return []

    token = await _get_amadeus_token()
    if token:
        base = (
            "https://api.amadeus.com"
            if settings.AMADEUS_ENV == "production"
            else "https://test.api.amadeus.com"
        )
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.get(
                    f"{base}/v1/reference-data/locations/hotels/by-geocode",
                    headers={"Authorization": f"Bearer {token}"},
                    params={"latitude": latitude, "longitude": longitude, "radius": 10, "radiusUnit": "KM"},
                )
                if resp.status_code == 200:
                    data = resp.json().get("data", [])
                    hotels = []
                    for h in data[:limit]:
                        geo = h.get("geoCode", {})
                        h_lat = geo.get("latitude")
                        h_lon = geo.get("longitude")
                        dist = (
                            haversine_km(latitude, longitude, h_lat, h_lon)
                            if h_lat is not None and h_lon is not None
                            else None
                        )
                        hotels.append(
                            {
                                "name": h.get("name", "Hotel").title(),
                                "location": destination_name,
                                "latitude": h_lat,
                                "longitude": h_lon,
                                "distance_from_attractions_km": dist,
                                "accommodation_type": accommodation_preference,
                                "rating": None,
                                "rating_verified": False,
                                "source_label": "live_api (Amadeus)",
                            }
                        )
                    if hotels:
                        return hotels
        except Exception as exc:
            logger.warning("Amadeus hotel search failed: %s", exc)

    # OpenStreetMap Overpass fallback for real local accommodations
    pref = accommodation_preference.lower()
    osm_filter = "hotel|hostel|guest_house|motel|resort"
    if "hostel" in pref:
        osm_filter = "hostel|guest_house|hotel"
    elif "resort" in pref:
        osm_filter = "resort|hotel"

    query = f"""
    [out:json][timeout:12];
    (
      node["tourism"~"{osm_filter}"](around:10000,{latitude},{longitude});
      way["tourism"~"{osm_filter}"](around:10000,{latitude},{longitude});
    );
    out center {limit * 2};
    """
    try:
        async with httpx.AsyncClient(timeout=14.0) as client:
            resp = await client.post(
                "https://overpass-api.de/api/interpreter",
                data={"data": query},
            )
            if resp.status_code == 200:
                elements = resp.json().get("elements", [])
                seen = set()
                hotels = []
                for el in elements:
                    tags = el.get("tags", {})
                    name = tags.get("name:en") or tags.get("name")
                    if not name or name.lower() in seen:
                        continue
                    seen.add(name.lower())
                    h_lat = el.get("lat") or el.get("center", {}).get("lat")
                    h_lon = el.get("lon") or el.get("center", {}).get("lon")
                    dist = (
                        haversine_km(latitude, longitude, h_lat, h_lon)
                        if h_lat is not None and h_lon is not None
                        else None
                    )
                    stars = tags.get("stars")
                    rating = None
                    rating_verified = False
                    if stars:
                        try:
                            rating = float(str(stars).split(";")[0])
                            rating_verified = True
                        except ValueError:
                            pass
                    amenities = []
                    if tags.get("internet_access") in ("wlan", "yes", "free"):
                        amenities.append("Wi-Fi")
                    if tags.get("air_conditioning") == "yes":
                        amenities.append("Air Conditioning")
                    if tags.get("swimming_pool") == "yes":
                        amenities.append("Pool")
                    if tags.get("breakfast") == "yes":
                        amenities.append("Breakfast")
                    if not amenities:
                        amenities = ["Standard Amenities (verify on booking)"]

                    hotels.append(
                        {
                            "name": name,
                            "location": tags.get("addr:street") or destination_name,
                            "latitude": h_lat,
                            "longitude": h_lon,
                            "distance_from_attractions_km": dist,
                            "accommodation_type": tags.get("tourism", accommodation_preference),
                            "rating": rating,
                            "rating_verified": rating_verified,
                            "amenities": amenities,
                            "booking_link": tags.get("website") or tags.get("url"),
                            "source_label": "open_data_api (OpenStreetMap)",
                        }
                    )
                    if len(hotels) >= limit:
                        break
                return hotels
    except Exception as exc:
        logger.warning("Overpass hotel query failed for %s: %s", destination_name, exc)

    return []
