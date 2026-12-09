import math
import logging
from typing import Optional, Dict, Any, Tuple
import httpx
from config import settings

logger = logging.getLogger(__name__)

USER_AGENT = "MultiAgentTravelPlanner/1.0 (contact@travelplanner.local)"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance between two lat/lon points in km."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


async def geocode_location(place_name: str) -> Dict[str, Any]:
    """
    Geocode a location using Google Maps Geocoding API if configured,
    falling back to OpenStreetMap Nominatim (live open-data API).
    """
    if settings.GOOGLE_MAPS_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    "https://maps.googleapis.com/maps/api/geocode/json",
                    params={"address": place_name, "key": settings.GOOGLE_MAPS_API_KEY},
                )
                data = resp.json()
                if data.get("status") == "OK" and data.get("results"):
                    res = data["results"][0]
                    loc = res["geometry"]["location"]
                    country = ""
                    for comp in res.get("address_components", []):
                        if "country" in comp.get("types", []):
                            country = comp.get("long_name", "")
                            break
                    return {
                        "name": res.get("formatted_address", place_name),
                        "country": country,
                        "latitude": loc["lat"],
                        "longitude": loc["lng"],
                        "source_label": "live_api (Google Maps)",
                    }
        except Exception as exc:
            logger.warning("Google Maps geocode failed for %s: %s", place_name, exc)

    # OpenStreetMap Nominatim fallback (real open-data API)
    try:
        async with httpx.AsyncClient(timeout=10.0, headers={"User-Agent": USER_AGENT}) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": place_name, "format": "json", "limit": 1, "addressdetails": 1},
            )
            results = resp.json()
            if results:
                top = results[0]
                addr = top.get("address", {})
                return {
                    "name": top.get("display_name", place_name).split(",")[0].strip(),
                    "country": addr.get("country", ""),
                    "latitude": float(top["lat"]),
                    "longitude": float(top["lon"]),
                    "source_label": "open_data_api (OpenStreetMap Nominatim)",
                }
    except Exception as exc:
        logger.warning("Nominatim geocode failed for %s: %s", place_name, exc)

    return {
        "name": place_name,
        "country": "",
        "latitude": None,
        "longitude": None,
        "source_label": "unavailable",
    }


async def estimate_route_distance_km(
    origin_coords: Tuple[Optional[float], Optional[float]],
    dest_coords: Tuple[Optional[float], Optional[float]],
) -> Optional[float]:
    """Compute straight-line distance in km if coordinates are available."""
    lat1, lon1 = origin_coords
    lat2, lon2 = dest_coords
    if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
        return None
    return haversine_km(lat1, lon1, lat2, lon2)
