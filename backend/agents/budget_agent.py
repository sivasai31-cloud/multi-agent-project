from typing import Optional
from schemas.trip_request import TripRequest
from schemas.agent_response import BudgetBreakdown, HotelOption
from schemas.itinerary import ItineraryAgentOutput
from services.budget_service import calculate_budget_breakdown


async def run_budget_agent(
    request: TripRequest,
    selected_hotel: Optional[HotelOption],
    itinerary: Optional[ItineraryAgentOutput],
    distance_km: Optional[float],
    local_transport_estimate: float = 0.0,
    discount_factor: float = 1.0,
) -> BudgetBreakdown:
    """
    AGENT 2: BUDGET AGENT
    Analyzes total budget, calculates all expense categories + 10% emergency reserve,
    verifies budget feasibility, and suggests cost-saving alternatives.
    """
    return calculate_budget_breakdown(
        request=request,
        selected_hotel=selected_hotel,
        itinerary=itinerary,
        distance_km=distance_km,
        local_transport_estimate=local_transport_estimate,
        discount_factor=discount_factor,
    )
