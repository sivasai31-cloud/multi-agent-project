import logging
from typing import List, Optional, Tuple
from pydantic import BaseModel, Field
from schemas.trip_request import TripRequest
from schemas.agent_response import (
    DestinationAgentOutput,
    AttractionItem,
    WeatherSummary,
    IndiaAdvisories,
)
from tools.maps_tool import geocode_location, estimate_route_distance_km
from tools.weather_tool import get_weather_forecast
from tools.destination_tool import fetch_nearby_attractions
from tools.transport_tool import build_transport_summary
from data.india_destinations import find_india_destination
from services.llm_client import generate_structured_json

logger = logging.getLogger(__name__)


class _LLMDestinationEnrichment(BaseModel):
    summary: str
    best_visiting_season: str
    recommended_activities: List[str] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)
    attractions: List[AttractionItem] = Field(default_factory=list)
    estimated_local_travel_expenses: float = 0.0


async def run_destination_agent(
    request: TripRequest,
    cost_saving_mode: bool = False,
) -> Tuple[DestinationAgentOutput, Optional[float]]:
    """
    AGENT 1: DESTINATION AGENT
    Researches Indian and international destinations, attractions, real weather,
    permit/monsoon advisories, regional cuisine, and intercity transport estimates.
    """
    india_match = find_india_destination(request.destination)
    origin_geo = await geocode_location(request.starting_location)
    dest_query = (
        f"{request.destination}, {request.destination_state}, India"
        if request.destination_state
        else (f"{request.destination}, India" if india_match else request.destination)
    )
    dest_geo = await geocode_location(dest_query)

    dest_lat = dest_geo.get("latitude") or (india_match["latitude"] if india_match else None)
    dest_lon = dest_geo.get("longitude") or (india_match["longitude"] if india_match else None)
    country = dest_geo.get("country") or ("India" if india_match else "")

    distance_km = await estimate_route_distance_km(
        (origin_geo.get("latitude"), origin_geo.get("longitude")),
        (dest_lat, dest_lon),
    )

    weather_raw = await get_weather_forecast(
        dest_lat, dest_lon, request.departure_date, request.return_date
    )
    weather = WeatherSummary(**weather_raw)

    raw_attractions = await fetch_nearby_attractions(
        dest_geo.get("name", request.destination), dest_lat, dest_lon, limit=12
    )

    is_inr = request.currency.upper() == "INR"
    fx = 84.0 if is_inr else 1.0
    default_local_travel = round(
        (8.0 if cost_saving_mode else 12.0) * fx * request.num_travelers * request.num_days, 2
    )

    is_india = bool(india_match) or "india" in country.lower() or is_inr
    india_advisories = None
    if is_india:
        india_advisories = IndiaAdvisories(
            is_india_trip=True,
            state=(india_match["state"] if india_match else (request.destination_state or "")),
            regional_language=(india_match["regional_language"] if india_match else "Hindi / Regional"),
            regional_cuisine=(india_match["regional_cuisine"] if india_match else "Regional Indian Cuisine"),
            permit_advisory=(india_match["permit_required"] if india_match else None),
            monsoon_advisory=(
                india_match["monsoon_advisory"]
                if india_match
                else "Check IMD monsoon alerts and hill road advisories during June–September."
            ),
            cultural_notes=(
                india_match["cultural_notes"]
                if india_match
                else "Respect local temple dress codes and carry valid government ID."
            ),
            timezone="IST (UTC+05:30)",
        )

    transport_summary = build_transport_summary(
        starting_location=request.starting_location,
        destination=request.destination,
        distance_km=distance_km,
        preferred_transport=request.preferred_transport,
        num_travelers=request.num_travelers,
        currency=request.currency,
        budget_category=request.budget_category,
    )

    llm_result = await generate_structured_json(
        system_prompt=(
            "You are the Destination Agent in a multi-agent travel planning team specializing in India and global travel. "
            "Analyze the destination, real weather data, India advisories (if applicable), and real POI list provided. "
            "Recommend attractions covering cultural, historical, spiritual, nature, and adventure experiences. "
            "Provide all costs in the requested currency."
        ),
        user_prompt=(
            f"Destination: {request.destination} ({country})\n"
            f"Multi-city stops: {', '.join(request.additional_stops) or 'None'}\n"
            f"Travel Dates: {request.departure_date} to {request.return_date} ({request.num_days} days)\n"
            f"Travelers: {request.num_travelers} (Adults: {request.adults}, Children: {request.children})\n"
            f"Travel Style: {request.travel_style}, Budget Tier: {request.budget_category}\n"
            f"Preferred Activities: {', '.join(request.preferred_activities) or 'General sightseeing'}\n"
            f"Cost-Saving Mode: {cost_saving_mode}\n"
            f"Weather Data: {weather.model_dump()}\n"
            f"Curated India DB Metadata: {india_match or 'None'}\n"
            f"Real POIs found nearby: {raw_attractions}\n"
            f"Return 6-10 well-curated attractions, recommended_activities, best_visiting_season, reasons, "
            f"and estimated_local_travel_expenses in {request.currency}."
        ),
        response_model=_LLMDestinationEnrichment,
    )

    if llm_result:
        for attr in llm_result.attractions:
            if attr.latitude is not None:
                attr.source_label = raw_attractions[0]["source_label"] if raw_attractions else "ai_generated"
            else:
                attr.source_label = "ai_generated"
        data_source = f"llm + {dest_geo.get('source_label', 'open_data')}"
        output = DestinationAgentOutput(
            destination_name=india_match["name"] if india_match else dest_geo.get("name", request.destination),
            country=country,
            latitude=dest_lat,
            longitude=dest_lon,
            summary=llm_result.summary,
            attractions=llm_result.attractions,
            recommended_activities=llm_result.recommended_activities,
            best_visiting_season=llm_result.best_visiting_season,
            weather=weather,
            estimated_local_travel_expenses=llm_result.estimated_local_travel_expenses or default_local_travel,
            reasons=llm_result.reasons,
            india_advisories=india_advisories,
            transport_summary=transport_summary,
            data_source=data_source,
        )
        return output, distance_km

    # Deterministic fallback using OpenStreetMap POIs + Curated India DB + Open-Meteo
    attractions: List[AttractionItem] = []
    for idx, poi in enumerate(raw_attractions[:10]):
        cat = str(poi.get("category", "sightseeing")).lower()
        is_free = any(k in cat for k in ("park", "garden", "viewpoint", "monument", "temple"))
        est_cost = 0.0 if (is_free or (cost_saving_mode and idx % 2 == 0)) else round((6.0 if "museum" in cat else 10.0) * fx, 2)
        attractions.append(
            AttractionItem(
                name=poi["name"],
                category=cat,
                description=f"Notable {cat.replace('_', ' ')} in {request.destination}.",
                latitude=poi.get("latitude"),
                longitude=poi.get("longitude"),
                estimated_cost=est_cost,
                estimated_duration_hours=2.0,
                best_time_of_day="morning" if idx % 3 == 0 else ("afternoon" if idx % 3 == 1 else "evening"),
                opening_hours=poi.get("opening_hours"),
                source_label=poi.get("source_label", "open_data_api"),
            )
        )

    if not attractions and india_match:
        for idx, name in enumerate(india_match["popular_attractions"]):
            attractions.append(
                AttractionItem(
                    name=name,
                    category=india_match["categories"][0] if india_match["categories"] else "sightseeing",
                    description=f"Signature landmark in {india_match['name']}, {india_match['state']}.",
                    latitude=dest_lat,
                    longitude=dest_lon,
                    estimated_cost=round((0.0 if idx % 2 == 0 else 5.0) * fx, 2),
                    estimated_duration_hours=2.0,
                    best_time_of_day="morning" if idx % 3 == 0 else ("afternoon" if idx % 3 == 1 else "evening"),
                    source_label="india_curated_db",
                )
            )
    elif not attractions:
        dest_label = dest_geo.get("name", request.destination)
        attractions = [
            AttractionItem(
                name=f"{dest_label} Heritage Core Walk",
                category="historical",
                description=f"Explore the historic quarter and local markets of {dest_label}.",
                latitude=dest_lat,
                longitude=dest_lon,
                estimated_cost=0.0,
                estimated_duration_hours=2.5,
                best_time_of_day="morning",
                source_label="estimated",
            ),
            AttractionItem(
                name=f"{dest_label} Central Market & Food Street",
                category="cultural",
                description=f"Sample regional cuisine and crafts in {dest_label}.",
                latitude=dest_lat,
                longitude=dest_lon,
                estimated_cost=round(8.0 * fx, 2),
                estimated_duration_hours=2.0,
                best_time_of_day="afternoon",
                source_label="estimated",
            ),
        ]

    prefs = request.preferred_activities or ["cultural exploration", "local cuisine", "sightseeing"]
    output = DestinationAgentOutput(
        destination_name=india_match["name"] if india_match else dest_geo.get("name", request.destination),
        country=country,
        latitude=dest_lat,
        longitude=dest_lon,
        summary=(
            india_match["description"]
            if india_match
            else f"{request.destination} offers {', '.join(prefs[:3])} tailored to your {request.travel_style} style."
        ),
        attractions=attractions,
        recommended_activities=[f"Explore {a.name} ({a.category})" for a in attractions[:5]],
        best_visiting_season=(
            india_match["best_season"]
            if india_match
            else "October to March is generally pleasant across most Indian plains; Apr–Jun for high Himalayas."
        ),
        weather=weather,
        estimated_local_travel_expenses=default_local_travel,
        reasons=[
            f"Aligned with your preferences: {', '.join(prefs[:3])}.",
            f"Weather outlook: {weather.summary}",
            f"Identified {len(attractions)} attractions.",
        ],
        india_advisories=india_advisories,
        transport_summary=transport_summary,
        data_source=f"{dest_geo.get('source_label', 'estimated')} + {weather.source_label}",
    )
    return output, distance_km
