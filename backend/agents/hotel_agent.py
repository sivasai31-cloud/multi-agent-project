import math
import logging
from typing import List, Optional
from schemas.trip_request import TripRequest
from schemas.agent_response import HotelAgentOutput, HotelOption
from tools.hotel_tool import fetch_hotels_near_destination

logger = logging.getLogger(__name__)


def _estimate_nightly_rate(
    accommodation_type: str,
    budget_category: str,
    currency: str,
    target_nightly_budget: Optional[float],
    tier_index: int,
    cost_saving_mode: bool,
) -> float:
    fx = 84.0 if currency.upper() == "INR" else 1.0
    base_usd = {
        "hostel": 14.0,
        "guest_house": 26.0,
        "homestay": 28.0,
        "budget": 24.0,
        "motel": 30.0,
        "hotel": 55.0,
        "boutique": 75.0,
        "resort": 110.0,
    }.get(accommodation_type.lower(), 52.0)

    cat_mult = {
        "backpacker": 0.52,
        "budget": 0.72,
        "standard": 1.0,
        "premium": 1.55,
        "luxury": 2.4,
    }.get(budget_category.lower(), 1.0)

    multipliers = [0.78, 0.95, 1.12, 1.35, 0.68]
    rate = base_usd * fx * cat_mult * multipliers[tier_index % len(multipliers)]

    if cost_saving_mode:
        rate *= 0.68

    if target_nightly_budget is not None and target_nightly_budget > 0:
        if tier_index in (0, 1, 4):
            rate = min(rate, max(12.0 * fx, target_nightly_budget * (0.78 if tier_index == 0 else 0.92)))

    return round(max(10.0 * fx, rate), 2)


async def run_hotel_agent(
    request: TripRequest,
    dest_lat: Optional[float],
    dest_lon: Optional[float],
    target_nightly_budget: Optional[float] = None,
    cost_saving_mode: bool = False,
) -> HotelAgentOutput:
    """
    AGENT 3: HOTEL AGENT
    Researches hotels, homestays, resorts, and hostels in Indian/global locations,
    comparing nightly rates, amenities, and proximity to attractions.
    """
    pref = (
        "hostel"
        if cost_saving_mode and request.accommodation_preference.lower() in ("hotel", "resort")
        else request.accommodation_preference
    )
    raw_hotels = await fetch_hotels_near_destination(
        request.destination, dest_lat, dest_lon, accommodation_preference=pref, limit=6
    )

    rooms_needed = math.ceil(request.num_travelers / 2)
    num_nights = request.num_nights
    options: List[HotelOption] = []

    for idx, h in enumerate(raw_hotels[:5]):
        acc_type = str(h.get("accommodation_type", pref))
        nightly = _estimate_nightly_rate(
            acc_type,
            request.budget_category,
            request.currency,
            target_nightly_budget,
            idx,
            cost_saving_mode,
        )
        total_cost = round(nightly * num_nights * rooms_needed, 2)
        options.append(
            HotelOption(
                name=h["name"],
                location=h.get("location", request.destination),
                latitude=h.get("latitude"),
                longitude=h.get("longitude"),
                price_per_night=nightly,
                total_accommodation_cost=total_cost,
                rating=h.get("rating"),
                rating_verified=bool(h.get("rating_verified", False)),
                amenities=h.get("amenities", ["Wi-Fi", "24h Desk"]),
                distance_from_attractions_km=h.get("distance_from_attractions_km"),
                booking_link=h.get("booking_link"),
                accommodation_type=acc_type,
                data_source=f"{h.get('source_label', 'estimated')} (pricing estimated)",
            )
        )

    if not options:
        for idx, label in enumerate(
            ["Central Comfort Stay", "Heritage Homestay", "Boutique Retreat"]
        ):
            nightly = _estimate_nightly_rate(
                pref,
                request.budget_category,
                request.currency,
                target_nightly_budget,
                idx,
                cost_saving_mode,
            )
            options.append(
                HotelOption(
                    name=f"{request.destination} {label}",
                    location=f"Central {request.destination}",
                    latitude=dest_lat,
                    longitude=dest_lon,
                    price_per_night=nightly,
                    total_accommodation_cost=round(nightly * num_nights * rooms_needed, 2),
                    rating=None,
                    rating_verified=False,
                    amenities=["Wi-Fi", "Central Location"],
                    distance_from_attractions_km=1.2,
                    booking_link=None,
                    accommodation_type=pref,
                    data_source="estimated (no live hotel API results)",
                )
            )

    options.sort(
        key=lambda o: (
            0 if (target_nightly_budget is None or o.price_per_night <= target_nightly_budget) else 1,
            o.distance_from_attractions_km if o.distance_from_attractions_km is not None else 5.0,
            o.price_per_night,
        )
    )
    selected = options[0]
    notes = (
        f"Evaluated {len(options)} {pref} options for {rooms_needed} room(s) over {num_nights} night(s). "
        f"Selected '{selected.name}' at {request.currency} {selected.price_per_night:,.2f}/night."
    )
    if cost_saving_mode:
        notes += " [Cost-saving mode applied per Budget/Coordinator review.]"

    return HotelAgentOutput(
        recommended_hotels=options,
        selected_hotel=selected,
        comparison_notes=notes,
        data_source=options[0].data_source,
    )
