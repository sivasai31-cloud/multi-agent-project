import pytest
from datetime import date, timedelta
from pydantic import ValidationError

from schemas.trip_request import TripRequest
from schemas.agent_response import HotelOption
from schemas.itinerary import ItineraryAgentOutput, DayItinerary, ActivitySlot
from services.budget_service import calculate_budget_breakdown


def test_trip_request_date_validation():
    with pytest.raises(ValidationError):
        TripRequest(
            starting_location="New York",
            destination="Lisbon",
            departure_date=date.today() + timedelta(days=10),
            return_date=date.today() + timedelta(days=5),
            num_travelers=2,
            total_budget=2500,
        )


def test_budget_calculation_and_overbudget_detection():
    req = TripRequest(
        starting_location="Boston",
        destination="Montreal",
        departure_date=date.today() + timedelta(days=20),
        return_date=date.today() + timedelta(days=24),
        num_travelers=2,
        total_budget=600.0,
        currency="USD",
        travel_style="balanced",
    )
    expensive_hotel = HotelOption(
        name="Grand Palace",
        location="Downtown",
        price_per_night=250.0,
        total_accommodation_cost=1000.0,
    )
    itinerary = ItineraryAgentOutput(
        days=[
            DayItinerary(
                day_number=i + 1,
                date=(req.departure_date + timedelta(days=i)).isoformat(),
                morning_activities=[
                    ActivitySlot(time_of_day="morning", title="Museum", estimated_cost=30.0)
                ],
            )
            for i in range(req.num_days)
        ]
    )
    breakdown = calculate_budget_breakdown(
        request=req,
        selected_hotel=expensive_hotel,
        itinerary=itinerary,
        distance_km=450.0,
    )
    assert breakdown.emergency_reserve == 60.0
    assert breakdown.is_within_budget is False
    assert breakdown.remaining_budget < 0
    assert len(breakdown.cost_saving_alternatives) > 0


def test_budget_calculation_within_budget():
    req = TripRequest(
        starting_location="London",
        destination="Edinburgh",
        departure_date=date.today() + timedelta(days=14),
        return_date=date.today() + timedelta(days=17),
        num_travelers=1,
        total_budget=2500.0,
        currency="USD",
        travel_style="budget",
    )
    budget_hotel = HotelOption(
        name="Old Town Hostel",
        location="Old Town",
        price_per_night=55.0,
        total_accommodation_cost=165.0,
    )
    breakdown = calculate_budget_breakdown(
        request=req,
        selected_hotel=budget_hotel,
        itinerary=None,
        distance_km=530.0,
    )
    assert breakdown.is_within_budget is True
    assert breakdown.remaining_budget > 0


@pytest.mark.asyncio
async def test_langgraph_workflow_with_revision_loop(monkeypatch):
    from graph.travel_workflow import execute_travel_workflow

    async def fake_geocode(place_name: str):
        return {
            "name": place_name,
            "country": "Portugal" if "Lisbon" in place_name else "USA",
            "latitude": 38.7223 if "Lisbon" in place_name else 40.7128,
            "longitude": -9.1393 if "Lisbon" in place_name else -74.0060,
            "source_label": "mocked_test",
        }

    async def fake_weather(lat, lon, dep, ret):
        return {
            "summary": "Mainly clear, average 21.0°C",
            "avg_temp_c": 21.0,
            "min_temp_c": 17.0,
            "max_temp_c": 25.0,
            "precipitation_chance": 10,
            "seasonal_suitability": "Ideal",
            "source_label": "mocked_test",
        }

    async def fake_attractions(dest, lat, lon, limit=12):
        return [
            {
                "name": f"Attraction {i}",
                "category": "museum" if i % 2 == 0 else "park",
                "latitude": 38.72 + i * 0.005,
                "longitude": -9.14 + i * 0.005,
                "opening_hours": "09:00-18:00",
                "source_label": "mocked_test",
            }
            for i in range(6)
        ]

    async def fake_hotels(dest, lat, lon, accommodation_preference="hotel", limit=8):
        return [
            {
                "name": f"Stay {i}",
                "location": "Baixa",
                "latitude": 38.71 + i * 0.004,
                "longitude": -9.13 + i * 0.004,
                "distance_from_attractions_km": 0.8 + i * 0.3,
                "accommodation_type": accommodation_preference,
                "rating": None,
                "rating_verified": False,
                "amenities": ["Wi-Fi"],
                "booking_link": None,
                "source_label": "mocked_test",
            }
            for i in range(3)
        ]

    async def fake_llm(*args, **kwargs):
        return None

    monkeypatch.setattr("agents.destination_agent.geocode_location", fake_geocode)
    monkeypatch.setattr("agents.destination_agent.get_weather_forecast", fake_weather)
    monkeypatch.setattr("agents.destination_agent.fetch_nearby_attractions", fake_attractions)
    monkeypatch.setattr("agents.hotel_agent.fetch_hotels_near_destination", fake_hotels)
    monkeypatch.setattr("agents.destination_agent.generate_structured_json", fake_llm)
    monkeypatch.setattr("agents.itinerary_agent.generate_structured_json", fake_llm)
    monkeypatch.setattr("agents.coordinator_agent.generate_structured_json", fake_llm)

    req = TripRequest(
        starting_location="New York",
        destination="Lisbon",
        departure_date=date.today() + timedelta(days=15),
        return_date=date.today() + timedelta(days=18),
        num_travelers=2,
        total_budget=1800.0,
        currency="USD",
        travel_style="balanced",
        accommodation_preference="hotel",
        preferred_activities=["Cultural & Museums"],
    )

    final_state = await execute_travel_workflow("test-trip-1", req)
    assert final_state["destination_plan"] is not None
    assert final_state["hotel_plan"] is not None
    assert final_state["budget_plan"] is not None
    assert final_state["itinerary_plan"] is not None
    assert len(final_state["itinerary_plan"].days) == req.num_days
    assert final_state["agent_states"]["CoordinatorAgent"].status == "completed"
    assert len(final_state["agent_messages"]) >= 5


def test_india_destination_database_and_api():
    from fastapi.testclient import TestClient
    from main import app
    from data.india_destinations import INDIA_DESTINATIONS, get_india_states

    assert len(INDIA_DESTINATIONS) >= 110
    states = get_india_states()
    for required_state in (
        "Andhra Pradesh",
        "Telangana",
        "Kerala",
        "Karnataka",
        "Tamil Nadu",
        "Goa",
        "Maharashtra",
        "Rajasthan",
        "Himachal Pradesh",
        "Uttarakhand",
        "Jammu and Kashmir",
        "Ladakh",
        "West Bengal",
        "Sikkim",
        "Uttar Pradesh",
        "Madhya Pradesh",
        "Gujarat",
        "Odisha",
    ):
        assert required_state in states

    client = TestClient(app)
    r_states = client.get("/api/destinations/india/states")
    assert r_states.status_code == 200
    assert "Hill Stations" in r_states.json()["categories"]

    r_kerala = client.get("/api/destinations/india", params={"state": "Kerala"})
    assert r_kerala.status_code == 200
    names = {d["name"] for d in r_kerala.json()["destinations"]}
    assert {"Munnar", "Alleppey", "Kochi"}.issubset(names)


def test_india_inr_budget_and_transport():
    from tools.transport_tool import build_transport_summary

    req = TripRequest(
        starting_location="Bengaluru",
        destination="Munnar",
        destination_state="Kerala",
        departure_date=date.today() + timedelta(days=10),
        return_date=date.today() + timedelta(days=14),
        num_travelers=2,
        adults=2,
        children=0,
        total_budget=45000.0,
        currency="INR",
        budget_category="standard",
        preferred_transport="train",
    )
    breakdown = calculate_budget_breakdown(
        request=req,
        selected_hotel=None,
        itinerary=None,
        distance_km=470.0,
    )
    assert breakdown.per_person_budget > 0
    assert breakdown.budget_per_day > 0
    assert breakdown.emergency_reserve == 4500.0
    assert breakdown.shopping_budget > 0

    tr = build_transport_summary(
        starting_location="Bengaluru",
        destination="Munnar",
        distance_km=470.0,
        preferred_transport="train",
        num_travelers=2,
        currency="INR",
    )
    assert tr.provider_link == "https://www.irctc.co.in/nget/train-search"
    assert tr.estimated_distance_km is not None
    assert tr.estimated_cost > 0

