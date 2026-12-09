import asyncio
from typing import Dict, List, Any
import json


class TripEventBus:
    """In-memory async pub/sub for streaming real-time agent execution events over SSE."""

    def __init__(self) -> None:
        self._subscribers: Dict[str, List[asyncio.Queue]] = {}
        self._history: Dict[str, List[Dict[str, Any]]] = {}

    def subscribe(self, trip_id: str) -> asyncio.Queue:
        queue: asyncio.Queue = asyncio.Queue()
        self._subscribers.setdefault(trip_id, []).append(queue)
        # Replay past events for late-connecting clients
        for event in self._history.get(trip_id, []):
            queue.put_nowait(event)
        return queue

    def unsubscribe(self, trip_id: str, queue: asyncio.Queue) -> None:
        subs = self._subscribers.get(trip_id, [])
        if queue in subs:
            subs.remove(queue)

    async def publish(self, trip_id: str, event_type: str, payload: Dict[str, Any]) -> None:
        event = {"type": event_type, "data": payload}
        self._history.setdefault(trip_id, []).append(event)
        for queue in list(self._subscribers.get(trip_id, [])):
            await queue.put(event)

    def clear_history(self, trip_id: str) -> None:
        self._history.pop(trip_id, None)


event_bus = TripEventBus()
