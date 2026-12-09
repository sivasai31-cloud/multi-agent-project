import logging
from typing import List, Dict, Any, Optional
import httpx
from config import settings

logger = logging.getLogger(__name__)


async def fetch_nearby_attractions(
    destination_name: str,
    latitude: Optional[float],
    longitude: Optional[float],
    limit: int = 12,
) -> List[Dict[str, Any]]:
    """
    Fetch real tourist attractions using Google Places API (if key set) or
    OpenStreetMap Overpass API (real open-data POI query).
    """
    if settings.GOOGLE_MAPS_API_KEY and latitude is not None and longitude is not None:
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.get(
                    "https://maps.googleapis.com/maps/api/place/nearbysearch/json",
                    params={
                        "location": f"{latitude},{longitude}",
                        "radius": 15000,
                        "type": "tourist_attraction",
                        "key": settings.GOOGLE_MAPS_API_KEY,
                    },
                )
                data = resp.json()
                results = data.get("results", [])
                if results:
                    attractions = []
                    for item in results[:limit]:
                        loc = item.get("geometry", {}).get("location", {})
                        attractions.append(
                            {
                                "name": item.get("name", "Attraction"),
                                "category": ", ".join(item.get("types", ["sightseeing"])[:2]),
                                "latitude": loc.get("lat"),
                                "longitude": loc.get("lng"),
                                "opening_hours": "Open now" if item.get("opening_hours", {}).get("open_now") else None,
                                "source_label": "live_api (Google Places)",
                            }
                        )
                    return attractions
        except Exception as exc:
            logger.warning("Google Places failed for %s: %s", destination_name, exc)

    if latitude is not None and longitude is not None:
        query = f"""
        [out:json][timeout:12];
        (
          node["tourism"~"attraction|museum|viewpoint|gallery|theme_park|zoo"](around:12000,{latitude},{longitude});
          node["historic"~"monument|castle|ruins|memorial"](around:12000,{latitude},{longitude});
          node["leisure"~"park|garden"](around:12000,{latitude},{longitude});
        );
        out body {limit * 2};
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
                    attractions = []
                    for el in elements:
                        tags = el.get("tags", {})
                        name = tags.get("name:en") or tags.get("name")
                        if not name or name.lower() in seen:
                            continue
                        seen.add(name.lower())
                        category = (
                            tags.get("tourism")
                            or tags.get("historic")
                            or tags.get("leisure")
                            or "sightseeing"
                        )
                        attractions.append(
                            {
                                "name": name,
                                "category": category,
                                "latitude": el.get("lat"),
                                "longitude": el.get("lon"),
                                "opening_hours": tags.get("opening_hours"),
                                "source_label": "open_data_api (OpenStreetMap Overpass)",
                            }
                        )
                        if len(attractions) >= limit:
                            break
                    if attractions:
                        return attractions
        except Exception as exc:
            logger.warning("Overpass attractions query failed for %s: %s", destination_name, exc)

    return []
