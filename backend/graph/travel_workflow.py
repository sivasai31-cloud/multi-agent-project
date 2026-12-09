import asyncio
import math
import logging
from datetime import datetime, timezone
from typing import TypedDict, Optional, List, Dict, Any
from langgraph.graph import StateGraph, END

from schemas.trip_request import TripRequest
from schemas.agent_response import (
    DestinationAgentOutput,
    HotelAgentOutput,
    BudgetBreakdown,
    AgentMessage,
    AgentExecutionState,
)
from schemas.itinerary import ItineraryAgentOutput
from agents.destination_agent import run_destination_agent
from agents.hotel_agent import run_hotel_agent
from agents.budget_agent import run_budget_agent
from agents.itinerary_agent import run_itinerary_agent
from agents.coordinator_agent import evaluate_and_reconcile
from services.event_bus import event_bus
from config import settings

logger = logging.getLogger(__name__)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _initial_agent_states() -> Dict[str, AgentExecutionState]:
    return {
        "CoordinatorAgent": AgentExecutionState(
            agent_name="CoordinatorAgent",
            role="Central Orchestrator",
            responsibility="Distribute tasks, reconcile findings, validate budget & feasibility, and synthesize the final plan.",
            status="pending",
            progress=0,
        ),
        "DestinationAgent": AgentExecutionState(
            agent_name="DestinationAgent",
            role="Destination & Weather Specialist",
            responsibility="Research attractions, activities, seasonal suitability, and real weather forecasts.",
            status="pending",
            progress=0,
        ),
        "HotelAgent": AgentExecutionState(
            agent_name="HotelAgent",
            role="Accommodation Specialist",
            responsibility="Find and compare hotels/hostels/resorts matching budget, amenities, and proximity.",
            status="pending",
            progress=0,
        ),
        "BudgetAgent": AgentExecutionState(
            agent_name="BudgetAgent",
            role="Financial Analyst",
            responsibility="Estimate transport, lodging, food, activities, 10% emergency reserve, and enforce budget limits.",
            status="pending",
            progress=0,
        ),
        "ItineraryAgent": AgentExecutionState(
            agent_name="ItineraryAgent",
            role="Schedule Architect",
            responsibility="Organize attractions geographically into day-wise morning, afternoon, and evening schedules.",
            status="pending",
            progress=0,
        ),
    }


class TravelWorkflowState(TypedDict):
    trip_id: str
    request: TripRequest
    destination_plan: Optional[DestinationAgentOutput]
    distance_km: Optional[float]
    hotel_plan: Optional[HotelAgentOutput]
    budget_plan: Optional[BudgetBreakdown]
    itinerary_plan: Optional[ItineraryAgentOutput]
    agent_states: Dict[str, AgentExecutionState]
    agent_messages: List[AgentMessage]
    revision_count: int
    max_revisions: int
    cost_saving_mode: bool
    discount_factor: float
    target_nightly_budget: Optional[float]
    should_revise: bool
    issues: List[str]
    coordinator_summary: str
    travel_recommendations: List[str]


async def _emit_snapshot(state: TravelWorkflowState, stage: str) -> None:
    await event_bus.publish(
        state["trip_id"],
        "agent_update",
        {
            "stage": stage,
            "revision_count": state["revision_count"],
            "agent_states": {k: v.model_dump() for k, v in state["agent_states"].items()},
            "latest_messages": [m.model_dump() for m in state["agent_messages"][-6:]],
        },
    )


async def coordinator_dispatch_node(state: TravelWorkflowState) -> TravelWorkflowState:
    req = state["request"]
    states = state["agent_states"]
    msgs = list(state["agent_messages"])

    states["CoordinatorAgent"].status = "running"
    states["CoordinatorAgent"].progress = 20
    states["CoordinatorAgent"].findings.append(
        f"Analyzed trip request: {req.starting_location} -> {req.destination} "
        f"({req.num_days} days, {req.num_travelers} travelers, budget {req.currency} {req.total_budget:,.2f})."
    )

    rooms_needed = math.ceil(req.num_travelers / 2)
    target_nightly = round((req.total_budget * 0.30) / max(1, req.num_nights * rooms_needed), 2)
    state["target_nightly_budget"] = target_nightly

    msgs.append(
        AgentMessage(
            timestamp=_now_iso(),
            sender="CoordinatorAgent",
            recipient="AllAgents",
            message_type="task",
            content=(
                f"Dispatching tasks for {req.destination}. Target accommodation cap: "
                f"{req.currency} {target_nightly:.2f}/night/room. Keep 10% emergency reserve."
            ),
        )
    )
    state["agent_messages"] = msgs
    await _emit_snapshot(state, "coordinator_dispatch")
    return state


async def destination_node(state: TravelWorkflowState) -> TravelWorkflowState:
    req = state["request"]
    states = state["agent_states"]
    msgs = list(state["agent_messages"])

    states["DestinationAgent"].status = "running"
    states["DestinationAgent"].progress = 35
    await _emit_snapshot(state, "destination_research")

    dest_plan, distance_km = await run_destination_agent(
        req, cost_saving_mode=state["cost_saving_mode"]
    )
    state["destination_plan"] = dest_plan
    state["distance_km"] = distance_km

    states["DestinationAgent"].status = "completed"
    states["DestinationAgent"].progress = 100
    states["DestinationAgent"].findings.append(
        f"Found {len(dest_plan.attractions)} attractions in {dest_plan.destination_name}."
    )
    states["DestinationAgent"].findings.append(
        f"Weather: {dest_plan.weather.summary} ({dest_plan.weather.source_label})."
    )

    msgs.append(
        AgentMessage(
            timestamp=_now_iso(),
            sender="DestinationAgent",
            recipient="CoordinatorAgent",
            message_type="finding",
            content=(
                f"Resolved {dest_plan.destination_name} ({len(dest_plan.attractions)} POIs). "
                f"Estimated route distance: {distance_km or 'unknown'} km. "
                f"Weather: {dest_plan.weather.summary}."
            ),
        )
    )
    state["agent_messages"] = msgs
    await _emit_snapshot(state, "destination_completed")
    return state


async def parallel_specialists_node(state: TravelWorkflowState) -> TravelWorkflowState:
    """Runs HotelAgent and ItineraryAgent concurrently once DestinationAgent completes."""
    req = state["request"]
    dest_plan = state["destination_plan"]
    assert dest_plan is not None
    states = state["agent_states"]
    msgs = list(state["agent_messages"])

    is_rev = state["revision_count"] > 0
    states["HotelAgent"].status = "revising" if is_rev else "running"
    states["HotelAgent"].progress = 45
    states["ItineraryAgent"].status = "revising" if is_rev else "running"
    states["ItineraryAgent"].progress = 45
    await _emit_snapshot(state, "parallel_specialists")

    hotel_task = run_hotel_agent(
        request=req,
        dest_lat=dest_plan.latitude,
        dest_lon=dest_plan.longitude,
        target_nightly_budget=state["target_nightly_budget"],
        cost_saving_mode=state["cost_saving_mode"],
    )
    itinerary_task = run_itinerary_agent(
        request=req,
        destination_plan=dest_plan,
        selected_hotel=state["hotel_plan"].selected_hotel if state["hotel_plan"] else None,
        cost_saving_mode=state["cost_saving_mode"],
    )

    hotel_plan, itinerary_plan = await asyncio.gather(hotel_task, itinerary_task)
    state["hotel_plan"] = hotel_plan
    state["itinerary_plan"] = itinerary_plan

    states["HotelAgent"].status = "completed"
    states["HotelAgent"].progress = 100
    if hotel_plan.selected_hotel:
        states["HotelAgent"].findings.append(
            f"Selected '{hotel_plan.selected_hotel.name}' at {req.currency} "
            f"{hotel_plan.selected_hotel.price_per_night:.2f}/night "
            f"(Total: {req.currency} {hotel_plan.selected_hotel.total_accommodation_cost:.2f})."
        )

    states["ItineraryAgent"].status = "completed"
    states["ItineraryAgent"].progress = 100
    states["ItineraryAgent"].findings.append(
        f"Built {len(itinerary_plan.days)}-day geographically clustered schedule."
    )

    msgs.append(
        AgentMessage(
            timestamp=_now_iso(),
            sender="HotelAgent",
            recipient="BudgetAgent",
            message_type="finding",
            content=(
                f"Sharing accommodation cost: {req.currency} "
                f"{hotel_plan.selected_hotel.total_accommodation_cost:.2f} "
                f"({hotel_plan.selected_hotel.name})."
                if hotel_plan.selected_hotel
                else "No hotel selected."
            ),
        )
    )
    msgs.append(
        AgentMessage(
            timestamp=_now_iso(),
            sender="ItineraryAgent",
            recipient="BudgetAgent",
            message_type="finding",
            content=f"Generated {len(itinerary_plan.days)}-day itinerary with daily activity estimates.",
        )
    )
    state["agent_messages"] = msgs
    await _emit_snapshot(state, "specialists_completed")
    return state


async def budget_reconcile_node(state: TravelWorkflowState) -> TravelWorkflowState:
    req = state["request"]
    dest_plan = state["destination_plan"]
    hotel_plan = state["hotel_plan"]
    itinerary_plan = state["itinerary_plan"]
    states = state["agent_states"]
    msgs = list(state["agent_messages"])

    states["BudgetAgent"].status = "revising" if state["revision_count"] > 0 else "running"
    states["BudgetAgent"].progress = 60
    await _emit_snapshot(state, "budget_analysis")

    budget_plan = await run_budget_agent(
        request=req,
        selected_hotel=hotel_plan.selected_hotel if hotel_plan else None,
        itinerary=itinerary_plan,
        distance_km=state["distance_km"],
        local_transport_estimate=dest_plan.estimated_local_travel_expenses if dest_plan else 0.0,
        discount_factor=state["discount_factor"],
    )
    state["budget_plan"] = budget_plan

    states["BudgetAgent"].status = "completed"
    states["BudgetAgent"].progress = 100
    states["BudgetAgent"].findings.append(
        f"Total estimated cost: {req.currency} {budget_plan.total_estimated_cost:,.2f} / "
        f"{req.currency} {budget_plan.total_budget:,.2f} "
        f"({'Within Budget' if budget_plan.is_within_budget else 'OVER BUDGET'})."
    )

    msgs.append(
        AgentMessage(
            timestamp=_now_iso(),
            sender="BudgetAgent",
            recipient="CoordinatorAgent",
            message_type="reconciliation" if budget_plan.is_within_budget else "warning",
            content=(
                f"Budget check: Total {req.currency} {budget_plan.total_estimated_cost:,.2f}, "
                f"Remaining {req.currency} {budget_plan.remaining_budget:,.2f}. "
                f"Within budget: {budget_plan.is_within_budget}."
            ),
        )
    )
    state["agent_messages"] = msgs
    await _emit_snapshot(state, "budget_completed")
    return state


async def coordinator_validate_node(state: TravelWorkflowState) -> TravelWorkflowState:
    req = state["request"]
    states = state["agent_states"]
    msgs = list(state["agent_messages"])

    states["CoordinatorAgent"].status = "running"
    states["CoordinatorAgent"].progress = 85

    eval_res = await evaluate_and_reconcile(
        request=req,
        destination_plan=state["destination_plan"],
        hotel_plan=state["hotel_plan"],
        budget_plan=state["budget_plan"],
        itinerary_plan=state["itinerary_plan"],
        revision_count=state["revision_count"],
        max_revisions=state["max_revisions"],
    )

    state["should_revise"] = eval_res["should_revise"]
    state["issues"] = eval_res["issues"]

    if eval_res["should_revise"]:
        msgs.append(
            AgentMessage(
                timestamp=_now_iso(),
                sender="CoordinatorAgent",
                recipient=", ".join(eval_res["revision_targets"]),
                message_type="revision_request",
                content=f"Revision #{state['revision_count'] + 1} requested: {'; '.join(eval_res['issues'])}",
            )
        )
        states["CoordinatorAgent"].findings.append(
            f"Requested revision #{state['revision_count'] + 1}: {'; '.join(eval_res['issues'])}"
        )
    else:
        state["coordinator_summary"] = eval_res["coordinator_summary"]
        state["travel_recommendations"] = eval_res["travel_recommendations"]
        states["CoordinatorAgent"].status = "completed"
        states["CoordinatorAgent"].progress = 100
        states["CoordinatorAgent"].findings.append(
            "All agent outputs validated and synthesized into final travel plan."
        )
        msgs.append(
            AgentMessage(
                timestamp=_now_iso(),
                sender="CoordinatorAgent",
                recipient="AllAgents",
                message_type="approval",
                content="Final travel plan approved and ready for presentation.",
            )
        )

    state["agent_messages"] = msgs
    await _emit_snapshot(state, "coordinator_validate")
    return state


async def revision_node(state: TravelWorkflowState) -> TravelWorkflowState:
    state["revision_count"] += 1
    state["cost_saving_mode"] = True
    state["discount_factor"] = max(0.68, state["discount_factor"] * 0.80)
    if state["target_nightly_budget"] is not None:
        state["target_nightly_budget"] = round(max(28.0, state["target_nightly_budget"] * 0.65), 2)
    await _emit_snapshot(state, f"revision_{state['revision_count']}")
    return state


def _route_after_validation(state: TravelWorkflowState) -> str:
    return "revise" if state["should_revise"] else "finalize"


def build_travel_graph():
    graph = StateGraph(TravelWorkflowState)
    graph.add_node("coordinator_dispatch", coordinator_dispatch_node)
    graph.add_node("destination_node", destination_node)
    graph.add_node("parallel_specialists", parallel_specialists_node)
    graph.add_node("budget_reconcile", budget_reconcile_node)
    graph.add_node("coordinator_validate", coordinator_validate_node)
    graph.add_node("revision", revision_node)

    graph.set_entry_point("coordinator_dispatch")
    graph.add_edge("coordinator_dispatch", "destination_node")
    graph.add_edge("destination_node", "parallel_specialists")
    graph.add_edge("parallel_specialists", "budget_reconcile")
    graph.add_edge("budget_reconcile", "coordinator_validate")
    graph.add_conditional_edges(
        "coordinator_validate",
        _route_after_validation,
        {"revise": "revision", "finalize": END},
    )
    graph.add_edge("revision", "parallel_specialists")
    return graph.compile()


travel_graph = build_travel_graph()


async def execute_travel_workflow(trip_id: str, request: TripRequest) -> TravelWorkflowState:
    initial_state: TravelWorkflowState = {
        "trip_id": trip_id,
        "request": request,
        "destination_plan": None,
        "distance_km": None,
        "hotel_plan": None,
        "budget_plan": None,
        "itinerary_plan": None,
        "agent_states": _initial_agent_states(),
        "agent_messages": [],
        "revision_count": 0,
        "max_revisions": settings.MAX_REVISION_ATTEMPTS,
        "cost_saving_mode": request.travel_style.lower() in ("budget", "backpacking"),
        "discount_factor": 1.0,
        "target_nightly_budget": None,
        "should_revise": False,
        "issues": [],
        "coordinator_summary": "",
        "travel_recommendations": [],
    }
    final_state = await travel_graph.ainvoke(initial_state)
    await event_bus.publish(trip_id, "completed", {"trip_id": trip_id, "status": "completed"})
    return final_state
