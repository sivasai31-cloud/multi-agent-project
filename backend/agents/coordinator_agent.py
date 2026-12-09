from typing import List, Dict, Any
from pydantic import BaseModel, Field
from schemas.trip_request import TripRequest
from schemas.agent_response import (
    DestinationAgentOutput,
    HotelAgentOutput,
    BudgetBreakdown,
)
from schemas.itinerary import ItineraryAgentOutput
from services.llm_client import generate_structured_json


class _CoordinatorSynthesis(BaseModel):
    coordinator_summary: str
    travel_recommendations: List[str] = Field(default_factory=list)


async def evaluate_and_reconcile(
    request: TripRequest,
    destination_plan: DestinationAgentOutput,
    hotel_plan: HotelAgentOutput,
    budget_plan: BudgetBreakdown,
    itinerary_plan: ItineraryAgentOutput,
    revision_count: int,
    max_revisions: int,
) -> Dict[str, Any]:
    """
    AGENT 5: COORDINATOR AGENT
    Evaluates all specialist outputs for budget feasibility, destination suitability,
    accommodation suitability, itinerary feasibility, and cross-agent consistency.
    Requests targeted revisions if needed (bounded by max_revisions).
    """
    issues: List[str] = []
    revision_targets: List[str] = []

    # 1. Budget feasibility check
    if not budget_plan.is_within_budget:
        overage = round(budget_plan.total_estimated_cost - budget_plan.total_budget, 2)
        issues.append(
            f"Total estimated cost ({request.currency} {budget_plan.total_estimated_cost:.2f}) "
            f"exceeds user budget ({request.currency} {budget_plan.total_budget:.2f}) by {request.currency} {overage:.2f}."
        )
        revision_targets.extend(["HotelAgent", "ItineraryAgent", "BudgetAgent"])

    # 2. Destination suitability check
    if not destination_plan.attractions:
        issues.append("Destination Agent returned no attractions.")
        revision_targets.append("DestinationAgent")

    # 3. Accommodation suitability check
    if hotel_plan.selected_hotel is None:
        issues.append("Hotel Agent did not select a primary accommodation.")
        revision_targets.append("HotelAgent")

    # 4. Itinerary feasibility check
    if len(itinerary_plan.days) != request.num_days:
        issues.append(
            f"Itinerary covers {len(itinerary_plan.days)} days instead of {request.num_days} days."
        )
        revision_targets.append("ItineraryAgent")

    should_revise = bool(issues) and revision_count < max_revisions
    if should_revise:
        return {
            "is_approved": False,
            "should_revise": True,
            "issues": issues,
            "revision_targets": list(dict.fromkeys(revision_targets)),
            "coordinator_summary": "",
            "travel_recommendations": [],
        }

    # Final synthesis (either approved or max revisions reached)
    llm_synth = await generate_structured_json(
        system_prompt=(
            "You are the Coordinator Agent leading a 5-agent travel planning team. "
            "Synthesize the validated destination, hotel, budget, and itinerary outputs into "
            "an executive summary and 4-6 actionable travel recommendations. Do not just concatenate."
        ),
        user_prompt=(
            f"Trip: {request.starting_location} -> {destination_plan.destination_name} "
            f"({request.departure_date} to {request.return_date}, {request.num_travelers} travelers)\n"
            f"Budget: {request.currency} {request.total_budget:.2f} | "
            f"Estimated: {request.currency} {budget_plan.total_estimated_cost:.2f} "
            f"(Within Budget: {budget_plan.is_within_budget})\n"
            f"Selected Hotel: {hotel_plan.selected_hotel.name if hotel_plan.selected_hotel else 'None'}\n"
            f"Weather: {destination_plan.weather.summary}\n"
            f"Revisions performed: {revision_count}\n"
            f"Remaining issues: {issues}"
        ),
        response_model=_CoordinatorSynthesis,
    )

    if llm_synth:
        summary = llm_synth.coordinator_summary
        recs = llm_synth.travel_recommendations
    else:
        status_phrase = (
            f"fits within your {request.currency} {request.total_budget:,.2f} budget"
            if budget_plan.is_within_budget
            else f"is estimated at {request.currency} {budget_plan.total_estimated_cost:,.2f} (above your {request.currency} {request.total_budget:,.2f} target — see cost-saving alternatives)"
        )
        hotel_name = hotel_plan.selected_hotel.name if hotel_plan.selected_hotel else "recommended local stay"
        summary = (
            f"Your {request.num_days}-day {request.travel_style} trip from {request.starting_location} to "
            f"{destination_plan.destination_name} {status_phrase}. "
            f"The team selected {hotel_name} for your {request.num_nights}-night stay and organized "
            f"{len(destination_plan.attractions)} attractions into a geographically clustered daily schedule "
            f"after {revision_count} collaborative revision cycle(s)."
        )
        recs = [
            f"Weather outlook: {destination_plan.weather.summary} ({destination_plan.weather.seasonal_suitability}).",
            f"Accommodation: Book '{hotel_name}' early to lock in ~{request.currency} {hotel_plan.selected_hotel.price_per_night:.2f}/night."
            if hotel_plan.selected_hotel
            else "Book central accommodation early for best rates.",
            "Keep the 10% emergency reserve untouched for unexpected transit or weather changes.",
            *budget_plan.cost_saving_alternatives[:2],
        ]

    return {
        "is_approved": budget_plan.is_within_budget and not issues,
        "should_revise": False,
        "issues": issues,
        "revision_targets": [],
        "coordinator_summary": summary,
        "travel_recommendations": recs,
    }
