import math
from typing import Optional, List
from schemas.trip_request import TripRequest
from schemas.agent_response import BudgetBreakdown, HotelOption
from schemas.itinerary import ItineraryAgentOutput
from tools.transport_tool import build_transport_summary


def estimate_intercity_transport(
    distance_km: Optional[float],
    num_travelers: int,
    travel_style: str,
    currency: str = "INR",
    preferred_transport: str = "train",
    budget_category: str = "standard",
    starting_location: str = "",
    destination: str = "",
) -> float:
    summary = build_transport_summary(
        starting_location=starting_location or "Origin",
        destination=destination or "Destination",
        distance_km=distance_km,
        preferred_transport=preferred_transport,
        num_travelers=num_travelers,
        currency=currency,
        budget_category=budget_category,
    )
    return summary.estimated_cost


def calculate_budget_breakdown(
    request: TripRequest,
    selected_hotel: Optional[HotelOption],
    itinerary: Optional[ItineraryAgentOutput],
    distance_km: Optional[float],
    local_transport_estimate: float = 0.0,
    discount_factor: float = 1.0,
) -> BudgetBreakdown:
    """
    Deterministically compute all 8 Indian/international travel expense categories
    plus per-person & per-day metrics, and verify budget feasibility.
    """
    num_nights = request.num_nights
    num_days = request.num_days
    travelers = request.num_travelers
    rooms_needed = math.ceil(travelers / 2)
    is_inr = request.currency.upper() == "INR"
    fx = 84.0 if is_inr else 1.0

    cat_mult = {
        "backpacker": 0.55,
        "budget": 0.78,
        "standard": 1.0,
        "premium": 1.45,
        "luxury": 2.2,
    }.get(request.budget_category.lower(), 1.0)

    transport_cost = round(
        estimate_intercity_transport(
            distance_km=distance_km,
            num_travelers=travelers,
            travel_style=request.travel_style,
            currency=request.currency,
            preferred_transport=request.preferred_transport,
            budget_category=request.budget_category,
            starting_location=request.starting_location,
            destination=request.destination,
        )
        * discount_factor,
        2,
    )

    if selected_hotel is not None:
        accommodation_cost = round(selected_hotel.price_per_night * num_nights * rooms_needed, 2)
    else:
        nightly_fallback = round(
            max(20.0 * fx, (request.total_budget * 0.28) / max(1, num_nights * rooms_needed)), 2
        )
        accommodation_cost = round(nightly_fallback * num_nights * rooms_needed, 2)

    # Daily food estimate per person (INR ~600-2800/day; USD ~18-110/day)
    daily_food_base_usd = {
        "backpacker": 9.0,
        "budget": 14.0,
        "standard": 22.0,
        "premium": 38.0,
        "luxury": 70.0,
    }.get(request.budget_category.lower(), 22.0)
    food_cost = round(daily_food_base_usd * fx * travelers * num_days * discount_factor, 2)

    # Entry tickets & adventure activities
    if itinerary and itinerary.days:
        raw_act = sum(
            slot.estimated_cost
            for day in itinerary.days
            for slot in (day.morning_activities + day.afternoon_activities + day.evening_activities)
        )
        entry_tickets_cost = round(raw_act * travelers * 0.55, 2)
        adventure_cost = round(raw_act * travelers * 0.45, 2)
        activity_cost = round(entry_tickets_cost + adventure_cost, 2)
    else:
        entry_tickets_cost = round(5.0 * fx * cat_mult * travelers * num_days * discount_factor, 2)
        adventure_cost = round(7.0 * fx * cat_mult * travelers * num_days * discount_factor, 2)
        activity_cost = round(entry_tickets_cost + adventure_cost, 2)

    local_transport = (
        round(local_transport_estimate * discount_factor, 2)
        if local_transport_estimate > 0
        else round(8.0 * fx * cat_mult * travelers * num_days * discount_factor, 2)
    )

    shopping_budget = round(6.0 * fx * cat_mult * travelers * discount_factor, 2)
    emergency_reserve = round(request.total_budget * 0.10, 2)
    misc_expenses = round(max(10.0 * fx, (food_cost + activity_cost) * 0.05), 2)

    total_estimated = round(
        transport_cost
        + accommodation_cost
        + food_cost
        + activity_cost
        + local_transport
        + shopping_budget
        + misc_expenses
        + emergency_reserve,
        2,
    )

    remaining = round(request.total_budget - total_estimated, 2)
    within_budget = total_estimated <= request.total_budget
    per_person = round(total_estimated / max(1, travelers), 2)
    per_day = round(total_estimated / max(1, num_days), 2)

    alternatives: List[str] = []
    if not within_budget:
        overage = round(total_estimated - request.total_budget, 2)
        alternatives.append(
            f"Estimated total exceeds budget by {request.currency} {overage:,.2f}. "
            "Consider switching to train/bus transport or a budget homestay/hostel."
        )
        alternatives.append("Use local metro, shared autos, or state buses instead of private cabs.")
        alternatives.append("Prioritize free heritage walks, ghats, and public viewpoints.")
    elif remaining < request.total_budget * 0.08:
        alternatives.append("Buffer is tight (<8%). Book accommodations with complimentary breakfast.")
        alternatives.append("Reserve IRCTC train or intercity tickets early to avoid surge pricing.")
    else:
        alternatives.append("Plan fits comfortably within budget with a 10% emergency reserve.")

    notes = (
        f"Calculated for {travelers} traveler(s) ({request.budget_category} tier), "
        f"{num_nights} night(s) / {num_days} day(s), {rooms_needed} room(s). "
        f"Includes 10% emergency reserve ({request.currency} {emergency_reserve:,.2f})."
    )

    return BudgetBreakdown(
        total_budget=round(request.total_budget, 2),
        total_estimated_cost=total_estimated,
        transportation_budget=transport_cost,
        accommodation_budget=accommodation_cost,
        food_budget=food_cost,
        activity_budget=activity_cost,
        local_transport_budget=local_transport,
        entry_tickets_budget=entry_tickets_cost,
        adventure_budget=adventure_cost,
        shopping_budget=shopping_budget,
        miscellaneous_expenses=misc_expenses,
        emergency_reserve=emergency_reserve,
        remaining_budget=remaining,
        per_person_budget=per_person,
        budget_per_day=per_day,
        budget_category=request.budget_category,
        is_within_budget=within_budget,
        cost_saving_alternatives=alternatives,
        notes=notes,
        data_source="calculated_and_estimated",
    )
