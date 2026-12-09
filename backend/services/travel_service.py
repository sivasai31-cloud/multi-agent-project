import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy import select, desc

from database import AsyncSessionLocal, TripRecord
from schemas.trip_request import TripRequest, TripUpdateRequest
from schemas.itinerary import FinalTravelPlan, ActivitySlot
from graph.travel_workflow import execute_travel_workflow, _initial_agent_states
from services.budget_service import calculate_budget_breakdown
from services.event_bus import event_bus

logger = logging.getLogger(__name__)

# Keep references to background tasks so they aren't garbage-collected
_running_tasks: Dict[str, asyncio.Task] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _run_and_persist(trip_id: str, request: TripRequest) -> None:
    try:
        final_state = await execute_travel_workflow(trip_id, request)
        now = _now_iso()
        plan = FinalTravelPlan(
            trip_id=trip_id,
            request=request,
            destination_plan=final_state["destination_plan"],
            hotel_plan=final_state["hotel_plan"],
            budget_plan=final_state["budget_plan"],
            itinerary_plan=final_state["itinerary_plan"],
            coordinator_summary=final_state["coordinator_summary"],
            travel_recommendations=final_state["travel_recommendations"],
            agent_messages=final_state["agent_messages"],
            agent_states=final_state["agent_states"],
            revision_count=final_state["revision_count"],
            status="completed",
            created_at=now,
            updated_at=now,
        )

        async with AsyncSessionLocal() as session:
            rec = await session.get(TripRecord, trip_id)
            if rec:
                rec.status = "completed"
                rec.destination = final_state["destination_plan"].destination_name
                rec.plan_json = plan.model_dump_json()
                rec.agent_states_json = json.dumps(
                    {k: v.model_dump() for k, v in final_state["agent_states"].items()}
                )
                rec.agent_messages_json = json.dumps(
                    [m.model_dump() for m in final_state["agent_messages"]]
                )
                rec.revision_count = final_state["revision_count"]
                rec.updated_at = datetime.now(timezone.utc)
                await session.commit()
    except Exception as exc:
        logger.exception("Workflow failed for trip %s: %s", trip_id, exc)
        await event_bus.publish(trip_id, "error", {"message": str(exc)})
        async with AsyncSessionLocal() as session:
            rec = await session.get(TripRecord, trip_id)
            if rec:
                rec.status = "failed"
                rec.updated_at = datetime.now(timezone.utc)
                await session.commit()
    finally:
        _running_tasks.pop(trip_id, None)


async def start_trip_planning(request: TripRequest) -> Dict[str, Any]:
    trip_id = str(uuid.uuid4())[:12]
    initial_states = _initial_agent_states()

    async with AsyncSessionLocal() as session:
        rec = TripRecord(
            id=trip_id,
            status="running",
            destination=request.destination,
            starting_location=request.starting_location,
            request_json=request.model_dump_json(),
            plan_json="{}",
            agent_states_json=json.dumps({k: v.model_dump() for k, v in initial_states.items()}),
            agent_messages_json="[]",
            revision_count=0,
        )
        session.add(rec)
        await session.commit()

    task = asyncio.create_task(_run_and_persist(trip_id, request))
    _running_tasks[trip_id] = task
    return {"trip_id": trip_id, "status": "running"}


async def get_trip_by_id(trip_id: str) -> Optional[Dict[str, Any]]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(TripRecord, trip_id)
        if not rec:
            return None

        if rec.status == "completed" and rec.plan_json and rec.plan_json != "{}":
            return json.loads(rec.plan_json)

        return {
            "trip_id": rec.id,
            "status": rec.status,
            "request": json.loads(rec.request_json),
            "agent_states": json.loads(rec.agent_states_json),
            "agent_messages": json.loads(rec.agent_messages_json),
            "revision_count": rec.revision_count,
        }


async def list_all_trips() -> List[Dict[str, Any]]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(TripRecord).order_by(desc(TripRecord.created_at)).limit(30))
        records = result.scalars().all()
        items = []
        for rec in records:
            req = json.loads(rec.request_json) if rec.request_json else {}
            items.append(
                {
                    "trip_id": rec.id,
                    "status": rec.status,
                    "destination": rec.destination,
                    "starting_location": rec.starting_location,
                    "departure_date": req.get("departure_date"),
                    "return_date": req.get("return_date"),
                    "total_budget": req.get("total_budget"),
                    "currency": req.get("currency", "USD"),
                    "num_travelers": req.get("num_travelers", 1),
                    "created_at": rec.created_at.isoformat() if rec.created_at else "",
                }
            )
        return items


async def update_trip_plan(trip_id: str, update: TripUpdateRequest) -> Optional[Dict[str, Any]]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(TripRecord, trip_id)
        if not rec:
            return None
        if not rec.plan_json or rec.plan_json == "{}":
            raise ValueError("Trip plan is not yet completed.")

        plan = FinalTravelPlan.model_validate_json(rec.plan_json)

        # Apply request-level updates
        req_data = plan.request.model_dump()
        if update.departure_date is not None:
            req_data["departure_date"] = update.departure_date
        if update.return_date is not None:
            req_data["return_date"] = update.return_date
        if update.total_budget is not None:
            req_data["total_budget"] = update.total_budget
        if update.num_travelers is not None:
            req_data["num_travelers"] = update.num_travelers

        updated_request = TripRequest.model_validate(req_data)

        # If full regeneration requested or dates/travelers changed
        if (
            update.regenerate_itinerary
            or update.departure_date is not None
            or update.return_date is not None
            or update.num_travelers is not None
        ):
            rec.status = "running"
            rec.request_json = updated_request.model_dump_json()
            await session.commit()
            event_bus.clear_history(trip_id)
            task = asyncio.create_task(_run_and_persist(trip_id, updated_request))
            _running_tasks[trip_id] = task
            return {"trip_id": trip_id, "status": "running", "regenerating": True}

        plan.request = updated_request

        # Replace hotel if requested
        if update.selected_hotel_name:
            for h in plan.hotel_plan.recommended_hotels:
                if h.name.lower() == update.selected_hotel_name.lower():
                    plan.hotel_plan.selected_hotel = h
                    break

        # Add activity if requested
        if update.add_activity:
            act = update.add_activity
            for day in plan.itinerary_plan.days:
                if day.day_number == act.day_number:
                    slot = ActivitySlot(
                        time_of_day=act.time_of_day,
                        title=act.title,
                        description=act.description or "User-added custom activity.",
                        location_name=act.location_name or plan.destination_plan.destination_name,
                        duration_hours=act.duration_hours,
                        estimated_cost=act.estimated_cost,
                        category=act.category,
                    )
                    if act.time_of_day == "morning":
                        day.morning_activities.append(slot)
                    elif act.time_of_day == "afternoon":
                        day.afternoon_activities.append(slot)
                    else:
                        day.evening_activities.append(slot)
                    day.estimated_daily_expenses = round(
                        day.estimated_daily_expenses + act.estimated_cost * plan.request.num_travelers, 2
                    )
                    break

        # Remove activity if requested
        if update.remove_activity_title:
            target_title = update.remove_activity_title.lower()
            for day in plan.itinerary_plan.days:
                if update.remove_activity_day and day.day_number != update.remove_activity_day:
                    continue
                for attr_list in (day.morning_activities, day.afternoon_activities, day.evening_activities):
                    for i, slot in enumerate(attr_list):
                        if slot.title.lower() == target_title:
                            removed = attr_list.pop(i)
                            day.estimated_daily_expenses = max(
                                0.0,
                                round(
                                    day.estimated_daily_expenses
                                    - removed.estimated_cost * plan.request.num_travelers,
                                    2,
                                ),
                            )
                            break

        # Recalculate budget deterministically
        plan.budget_plan = calculate_budget_breakdown(
            request=plan.request,
            selected_hotel=plan.hotel_plan.selected_hotel,
            itinerary=plan.itinerary_plan,
            distance_km=None,
            local_transport_estimate=plan.destination_plan.estimated_local_travel_expenses,
        )
        plan.updated_at = _now_iso()

        rec.request_json = plan.request.model_dump_json()
        rec.plan_json = plan.model_dump_json()
        rec.updated_at = datetime.now(timezone.utc)
        await session.commit()
        return plan.model_dump()
