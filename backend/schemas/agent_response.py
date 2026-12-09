from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class AttractionItem(BaseModel):
    name: str
    category: str = "sightseeing"
    description: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    estimated_cost: float = 0.0
    estimated_duration_hours: float = 2.0
    best_time_of_day: str = "morning"
    opening_hours: Optional[str] = None
    source_label: str = "estimated"


class WeatherSummary(BaseModel):
    summary: str
    avg_temp_c: Optional[float] = None
    min_temp_c: Optional[float] = None
    max_temp_c: Optional[float] = None
    precipitation_chance: Optional[int] = None
    seasonal_suitability: str = "Suitable"
    source_label: str = "estimated"


class IndiaAdvisories(BaseModel):
    is_india_trip: bool = False
    state: str = ""
    regional_language: str = ""
    regional_cuisine: str = ""
    permit_advisory: Optional[str] = None
    monsoon_advisory: Optional[str] = None
    cultural_notes: Optional[str] = None
    timezone: str = "IST (UTC+05:30)"


class TransportOptionSummary(BaseModel):
    starting_point: str
    destination: str
    estimated_distance_km: Optional[float] = None
    estimated_duration_hours: Optional[float] = None
    transport_type: str = "train"
    estimated_cost: float = 0.0
    provider_link: Optional[str] = None
    notes: str = ""
    data_source: str = "estimated"


class DestinationAgentOutput(BaseModel):
    destination_name: str
    country: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    summary: str = ""
    attractions: List[AttractionItem] = Field(default_factory=list)
    recommended_activities: List[str] = Field(default_factory=list)
    best_visiting_season: str = ""
    weather: WeatherSummary
    estimated_local_travel_expenses: float = 0.0
    reasons: List[str] = Field(default_factory=list)
    india_advisories: Optional[IndiaAdvisories] = None
    transport_summary: Optional[TransportOptionSummary] = None
    data_source: str = "estimated"


class HotelOption(BaseModel):
    name: str
    location: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    price_per_night: float
    total_accommodation_cost: float
    rating: Optional[float] = None
    rating_verified: bool = False
    amenities: List[str] = Field(default_factory=list)
    distance_from_attractions_km: Optional[float] = None
    booking_link: Optional[str] = None
    accommodation_type: str = "hotel"
    data_source: str = "estimated"


class HotelAgentOutput(BaseModel):
    recommended_hotels: List[HotelOption] = Field(default_factory=list)
    selected_hotel: Optional[HotelOption] = None
    comparison_notes: str = ""
    data_source: str = "estimated"


class BudgetBreakdown(BaseModel):
    total_budget: float
    total_estimated_cost: float
    transportation_budget: float
    accommodation_budget: float
    food_budget: float
    activity_budget: float
    local_transport_budget: float
    entry_tickets_budget: float = 0.0
    adventure_budget: float = 0.0
    shopping_budget: float = 0.0
    miscellaneous_expenses: float
    emergency_reserve: float
    remaining_budget: float
    per_person_budget: float = 0.0
    budget_per_day: float = 0.0
    budget_category: str = "standard"
    is_within_budget: bool
    cost_saving_alternatives: List[str] = Field(default_factory=list)
    notes: str = ""
    data_source: str = "estimated"


class AgentMessage(BaseModel):
    timestamp: str
    sender: str
    recipient: str
    message_type: Literal[
        "task",
        "finding",
        "revision_request",
        "reconciliation",
        "approval",
        "warning",
    ]
    content: str


class AgentExecutionState(BaseModel):
    agent_name: str
    role: str
    responsibility: str
    status: Literal["pending", "running", "revising", "completed", "error"] = "pending"
    progress: int = 0
    findings: List[str] = Field(default_factory=list)
    error: Optional[str] = None
