from datetime import timedelta
from typing import List, Optional
from schemas.trip_request import TripRequest
from schemas.agent_response import DestinationAgentOutput, HotelOption, AttractionItem
from schemas.itinerary import ItineraryAgentOutput, DayItinerary, ActivitySlot
from tools.maps_tool import haversine_km
from services.llm_client import generate_structured_json


def _cluster_attractions_geographically(attractions: List[AttractionItem]) -> List[AttractionItem]:
    """Order attractions using nearest-neighbor traversal to minimize cross-city travel."""
    if len(attractions) <= 2:
        return attractions

    remaining = list(attractions)
    ordered = [remaining.pop(0)]

    while remaining:
        last = ordered[-1]
        if last.latitude is None or last.longitude is None:
            ordered.append(remaining.pop(0))
            continue

        best_idx = 0
        best_dist = float("inf")
        for i, cand in enumerate(remaining):
            if cand.latitude is not None and cand.longitude is not None:
                d = haversine_km(last.latitude, last.longitude, cand.latitude, cand.longitude)
                if d < best_dist:
                    best_dist = d
                    best_idx = i
        ordered.append(remaining.pop(best_idx))

    return ordered


def _build_regional_food_list(
    destination_plan: DestinationAgentOutput,
    dietary_preference: str,
    cost_saving_mode: bool,
) -> List[str]:
    diet = dietary_preference.lower().strip()
    regional = (
        destination_plan.india_advisories.regional_cuisine
        if destination_plan.india_advisories and destination_plan.india_advisories.regional_cuisine
        else ""
    )

    if diet == "jain":
        base = [
            "Pure Jain Satvik breakfast (no onion/garlic)",
            f"Jain-friendly {regional.split(',')[0] if regional else 'regional'} thali lunch",
            "Jain temple-quarter or verified pure-veg dinner",
        ]
    elif diet == "vegan":
        base = [
            "Plant-based local breakfast (idli/poha/fruit & spiced chai without dairy)",
            f"Vegan-adapted {regional.split(',')[0] if regional else 'regional'} lunch",
            "Plant-based regional dinner & local market snacks",
        ]
    elif diet == "vegetarian":
        base = [
            "Traditional vegetarian breakfast & filter coffee/chai",
            f"Authentic vegetarian {regional or 'regional thali'} lunch",
            "Local vegetarian food street & heritage dining",
        ]
    else:
        if regional:
            parts = [p.strip() for p in regional.split(",") if p.strip()]
            base = [
                f"Morning local breakfast & regional chai/coffee",
                f"Specialty lunch: {parts[0]}",
                f"Evening food walk: {', '.join(parts[1:3]) or parts[0]}",
            ]
        else:
            base = (
                [
                    "Local street food market & bakery breakfast",
                    "Budget neighborhood cafe lunch",
                    "Authentic local bistro dinner",
                ]
                if cost_saving_mode
                else [
                    "Artisanal cafe breakfast near your stay",
                    "Regional specialty lunch in the cultural quarter",
                    "Scenic dinner at a highly rated local restaurant",
                ]
            )
    return base


async def run_itinerary_agent(
    request: TripRequest,
    destination_plan: DestinationAgentOutput,
    selected_hotel: Optional[HotelOption],
    cost_saving_mode: bool = False,
) -> ItineraryAgentOutput:
    """
    AGENT 4: ITINERARY AGENT
    Creates a practical day-wise schedule organized geographically, including regional
    Indian/local cuisine respecting dietary preferences, weather notes, and daily costs.
    """
    ordered_attractions = _cluster_attractions_geographically(destination_plan.attractions)
    is_inr = request.currency.upper() == "INR"
    fx = 84.0 if is_inr else 1.0

    llm_itinerary = await generate_structured_json(
        system_prompt=(
            "You are the Itinerary Agent in a multi-agent travel planning team. "
            "Organize the provided attractions into a practical day-by-day schedule. "
            "Group nearby attractions on the same day to avoid unnecessary travel. "
            "Include morning, afternoon, and evening activities, regional food recommendations "
            "strictly respecting the user's dietary_preference, local markets/food streets, "
            "weather/permit considerations, travel_duration_minutes, and realistic "
            f"estimated_daily_expenses in {request.currency}."
        ),
        user_prompt=(
            f"Destination: {destination_plan.destination_name} ({destination_plan.country})\n"
            f"Multi-city stops: {', '.join(request.additional_stops) or 'None'}\n"
            f"Dates: {request.departure_date} to {request.return_date} ({request.num_days} days)\n"
            f"Travelers: {request.num_travelers} (Adults: {request.adults}, Children: {request.children})\n"
            f"Style: {request.travel_style}, Budget Tier: {request.budget_category}\n"
            f"Dietary Preference: {request.dietary_preference}\n"
            f"India Advisories: {destination_plan.india_advisories.model_dump() if destination_plan.india_advisories else 'None'}\n"
            f"Selected Hotel: {selected_hotel.name if selected_hotel else 'Central stay'}\n"
            f"Weather: {destination_plan.weather.summary}\n"
            f"Cost-Saving Mode: {cost_saving_mode}\n"
            f"Geographically ordered attractions: {[a.model_dump() for a in ordered_attractions]}\n"
            f"Generate exactly {request.num_days} DayItinerary objects."
        ),
        response_model=ItineraryAgentOutput,
    )

    if llm_itinerary and len(llm_itinerary.days) == request.num_days:
        llm_itinerary.data_source = f"llm + {destination_plan.data_source}"
        return llm_itinerary

    days: List[DayItinerary] = []
    num_days = request.num_days
    pool = list(ordered_attractions)
    if cost_saving_mode:
        pool.sort(key=lambda a: a.estimated_cost)

    food_pool = _build_regional_food_list(
        destination_plan, request.dietary_preference, cost_saving_mode
    )

    attr_idx = 0
    for d in range(num_days):
        day_date = (request.departure_date + timedelta(days=d)).isoformat()
        morning: List[ActivitySlot] = []
        afternoon: List[ActivitySlot] = []
        evening: List[ActivitySlot] = []

        if d == 0:
            morning.append(
                ActivitySlot(
                    time_of_day="morning",
                    title=f"Arrival via {request.preferred_transport.title()} & Check-in",
                    description=f"Arrive from {request.starting_location}, check in at {selected_hotel.name if selected_hotel else 'your stay'}, and refresh.",
                    location_name=selected_hotel.location if selected_hotel else destination_plan.destination_name,
                    latitude=selected_hotel.latitude if selected_hotel else destination_plan.latitude,
                    longitude=selected_hotel.longitude if selected_hotel else destination_plan.longitude,
                    duration_hours=2.0,
                    estimated_cost=0.0,
                    category="logistics",
                )
            )

        for slot_name, target_list in [("morning", morning), ("afternoon", afternoon), ("evening", evening)]:
            if d == 0 and slot_name == "morning":
                continue
            if d == num_days - 1 and slot_name == "evening":
                target_list.append(
                    ActivitySlot(
                        time_of_day="evening",
                        title=f"Departure to {request.starting_location}",
                        description="Check out and proceed to the station/airport/highway for your return journey.",
                        location_name=destination_plan.destination_name,
                        latitude=destination_plan.latitude,
                        longitude=destination_plan.longitude,
                        duration_hours=2.0,
                        estimated_cost=0.0,
                        category="logistics",
                    )
                )
                continue

            if attr_idx < len(pool):
                attr = pool[attr_idx]
                attr_idx += 1
                cost = 0.0 if (cost_saving_mode and attr.estimated_cost > 10 * fx) else attr.estimated_cost
                target_list.append(
                    ActivitySlot(
                        time_of_day=slot_name,
                        title=attr.name,
                        description=attr.description,
                        location_name=attr.name,
                        latitude=attr.latitude,
                        longitude=attr.longitude,
                        duration_hours=attr.estimated_duration_hours,
                        estimated_cost=cost,
                        category=attr.category,
                        notes=f"Opening hours: {attr.opening_hours}" if attr.opening_hours else None,
                    )
                )
            else:
                label = (
                    "Local Bazaar & Craft Market Walk"
                    if slot_name != "evening"
                    else "Sunset Viewpoint & Regional Food Street"
                )
                target_list.append(
                    ActivitySlot(
                        time_of_day=slot_name,
                        title=label,
                        description=f"Explore local markets, handicrafts, and evening ambiance in {destination_plan.destination_name}.",
                        location_name=destination_plan.destination_name,
                        latitude=destination_plan.latitude,
                        longitude=destination_plan.longitude,
                        duration_hours=1.5,
                        estimated_cost=0.0,
                        category="cultural",
                    )
                )

        coords = [
            (s.latitude, s.longitude)
            for s in (morning + afternoon + evening)
            if s.latitude is not None and s.longitude is not None
        ]
        total_km = 0.0
        for i in range(len(coords) - 1):
            total_km += haversine_km(coords[i][0], coords[i][1], coords[i + 1][0], coords[i + 1][1])
        travel_mins = max(20, min(120, int(round(total_km * 4.5 + 15))))

        daily_act_cost = sum(s.estimated_cost for s in (morning + afternoon + evening))
        daily_food = (12.0 if cost_saving_mode else 22.0) * fx * request.num_travelers
        daily_local = 8.0 * fx * request.num_travelers
        daily_total = round(daily_act_cost * request.num_travelers + daily_food + daily_local, 2)

        themes = [
            "Arrival & Local Orientation",
            "Heritage Landmarks & Regional Flavors",
            "Nature, Culture & Scenic Trails",
            "Markets, Crafts & Leisure",
            "Final Exploration & Departure",
        ]
        theme = themes[0] if d == 0 else (themes[-1] if d == num_days - 1 else themes[min(d, len(themes) - 2)])

        days.append(
            DayItinerary(
                day_number=d + 1,
                date=day_date,
                theme=theme,
                morning_activities=morning,
                afternoon_activities=afternoon,
                evening_activities=evening,
                food_recommendations=food_pool,
                travel_duration_minutes=travel_mins,
                estimated_daily_expenses=daily_total,
                weather_note=destination_plan.weather.summary,
            )
        )

    notes = [
        "Attractions are ordered geographically to minimize transit time.",
        f"Weather advisory: {destination_plan.weather.seasonal_suitability}.",
        f"Dietary preference applied: {request.dietary_preference.replace('_', ' ').title()}.",
    ]
    if cost_saving_mode:
        notes.append("Cost-saving schedule active: prioritized free/low-cost attractions and budget dining.")

    return ItineraryAgentOutput(
        days=days,
        scheduling_notes=notes,
        data_source="geographic_clustering + estimated",
    )
