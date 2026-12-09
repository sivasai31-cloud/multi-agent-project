from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field, model_validator


class TripRequest(BaseModel):
    starting_location: str = Field(..., min_length=2, max_length=150)
    destination: str = Field(..., min_length=2, max_length=150)
    destination_state: Optional[str] = Field(default=None, max_length=100)
    additional_stops: List[str] = Field(default_factory=list)
    departure_date: date
    return_date: date
    num_travelers: int = Field(default=2, ge=1, le=20)
    adults: int = Field(default=2, ge=1, le=20)
    children: int = Field(default=0, ge=0, le=15)
    total_budget: float = Field(..., gt=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    travel_style: str = Field(default="balanced")
    budget_category: str = Field(default="standard")  # backpacker, budget, standard, premium, luxury
    preferred_transport: str = Field(default="train")  # train, flight, bus, car, bike, self-drive
    accommodation_preference: str = Field(default="hotel")
    dietary_preference: str = Field(default="no_restriction")
    preferred_activities: List[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates_and_travelers(self) -> "TripRequest":
        if self.return_date <= self.departure_date:
            raise ValueError("return_date must be after departure_date")
        trip_days = (self.return_date - self.departure_date).days
        if trip_days > 30:
            raise ValueError("Trip duration cannot exceed 30 days")
        if self.adults + self.children > self.num_travelers:
            self.num_travelers = self.adults + self.children
        return self

    @property
    def num_nights(self) -> int:
        return max(1, (self.return_date - self.departure_date).days)

    @property
    def num_days(self) -> int:
        return self.num_nights + 1


class ActivityModification(BaseModel):
    day_number: int = Field(..., ge=1)
    time_of_day: str = Field(..., pattern="^(morning|afternoon|evening)$")
    title: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="")
    location_name: str = Field(default="")
    duration_hours: float = Field(default=2.0, gt=0, le=12)
    estimated_cost: float = Field(default=0.0, ge=0)
    category: str = Field(default="custom")


class TripUpdateRequest(BaseModel):
    departure_date: Optional[date] = None
    return_date: Optional[date] = None
    total_budget: Optional[float] = Field(default=None, gt=0)
    num_travelers: Optional[int] = Field(default=None, ge=1, le=20)
    selected_hotel_name: Optional[str] = None
    add_activity: Optional[ActivityModification] = None
    remove_activity_title: Optional[str] = None
    remove_activity_day: Optional[int] = None
    regenerate_itinerary: bool = False
