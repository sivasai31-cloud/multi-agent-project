import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from config import settings
from database import init_db
from data.india_destinations import (
    INDIA_CATEGORIES,
    get_india_states,
    filter_india_destinations,
)
from schemas.trip_request import TripRequest, TripUpdateRequest
from services.travel_service import (
    start_trip_planning,
    get_trip_by_id,
    list_all_trips,
    update_trip_plan,
)
from services.event_bus import event_bus

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Intelligent Multi-Agent Travel Planner API",
    version="1.0.0",
    description="LangGraph-powered 5-agent collaborative travel planning backend.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "llm_provider": settings.active_llm_provider,
        "google_maps_configured": bool(settings.GOOGLE_MAPS_API_KEY),
        "amadeus_configured": bool(settings.AMADEUS_CLIENT_ID and settings.AMADEUS_CLIENT_SECRET),
        "openweather_configured": bool(settings.OPENWEATHER_API_KEY),
    }


@app.get("/api/destinations/india/states")
async def list_india_states_and_categories():
    return {
        "states": get_india_states(),
        "categories": INDIA_CATEGORIES,
    }


@app.get("/api/destinations/india")
async def list_india_destinations(
    state: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    tag: Optional[str] = Query(default=None),
):
    items = filter_india_destinations(state=state, category=category, search=search, tag=tag)
    return {"destinations": items, "total": len(items)}


@app.post("/api/trips/plan")
async def create_trip_plan(request: TripRequest):
    result = await start_trip_planning(request)
    return result


@app.get("/api/trips")
async def get_trips():
    return {"trips": await list_all_trips()}


@app.get("/api/trips/{trip_id}")
async def get_trip(trip_id: str):
    trip = await get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    return trip


@app.patch("/api/trips/{trip_id}")
async def patch_trip(trip_id: str, update: TripUpdateRequest):
    try:
        updated = await update_trip_plan(trip_id, update)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not updated:
        raise HTTPException(status_code=404, detail="Trip not found")
    return updated


@app.get("/api/trips/{trip_id}/stream")
async def stream_trip_agents(trip_id: str):
    """Server-Sent Events stream for real-time multi-agent execution state."""
    trip = await get_trip_by_id(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    async def event_generator():
        queue = event_bus.subscribe(trip_id)
        try:
            # If already completed before SSE connected, send final snapshot immediately
            if trip.get("status") == "completed":
                yield f"event: agent_update\ndata: {json.dumps({'stage': 'completed', 'revision_count': trip.get('revision_count', 0), 'agent_states': trip.get('agent_states', {}), 'latest_messages': trip.get('agent_messages', [])[-6:]})}\n\n"
                yield f"event: completed\ndata: {json.dumps({'trip_id': trip_id, 'status': 'completed'})}\n\n"
                return

            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=25.0)
                    yield f"event: {event['type']}\ndata: {json.dumps(event['data'])}\n\n"
                    if event["type"] in ("completed", "error"):
                        break
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
        finally:
            event_bus.unsubscribe(trip_id, queue)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
