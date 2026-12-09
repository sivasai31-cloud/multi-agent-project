from typing import List, Optional, Dict, Literal
from pydantic import BaseModel, Field
from schemas.trip_request import TripRequest
from schemas.agent_response import (
    DestinationAgentOutput,
    HotelAgentOutput,
    BudgetBreakdown,
    AgentMessage,
    AgentExecutionState,
)


class ActivitySlot(BaseModel):
    time_of_day: Literal["morning", "afternoon", "evening"]
    title: str
    description: str = ""
    location_name: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    duration_hours: float = 2.0
    estimated_cost: float = 0.0
    category: str = "sightseeing"
    notes: Optional[str] = None


class DayItinerary(BaseModel):
    day_number: int
    date: str
    theme: str = ""
    morning_activities: List[ActivitySlot] = Field(default_factory=list)
    afternoon_activities: List[ActivitySlot] = Field(default_factory=list)
    evening_activities: List[ActivitySlot] = Field(default_factory=list)
    food_recommendations: List[str] = Field(default_factory=list)
    travel_duration_minutes: int = 30
    estimated_daily_expenses: float = 0.0
    weather_note: Optional[str] = None


class ItineraryAgentOutput(BaseModel):
    days: List[DayItinerary] = Field(default_factory=list)
    scheduling_notes: List[str] = Field(default_factory=list)
    data_source: str = "estimated"


class FinalTravelPlan(BaseModel):
    trip_id: str
    request: TripRequest
    destination_plan: DestinationAgentOutput
    hotel_plan: HotelAgentOutput
    budget_plan: BudgetBreakdown
    itinerary_plan: ItineraryAgentOutput
    coordinator_summary: str = ""
    travel_recommendations: List[str] = Field(default_factory=list)
    agent_messages: List[AgentMessage] = Field(default_factory=list)
    agent_states: Dict[str, AgentExecutionState] = Field(default_factory=dict)
    revision_count: int = 0
    status: str = "completed"
    created_at: str = ""
    updated_at: str = ""
