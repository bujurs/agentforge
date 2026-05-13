"""Event Bus — Pub/sub system for inter-agent communication."""

from __future__ import annotations

import asyncio
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Awaitable


@dataclass
class Event:
    """Event object for the pub/sub system."""
    type: str
    source: str
    data: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)


EventHandler = Callable[[Event], Awaitable[None]]


class EventBus:
    """
    Asynchronous event bus for agent communication.
    
    Supports:
    - Topic-based pub/sub with wildcards
    - Async event handlers
    - Event history with configurable retention
    - Event filtering and transformation
    - Replay capability for debugging
    """

    def __init__(self, max_history: int = 1000):
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)
        self._history: list[Event] = []
        self._max_history = max_history
        self._event_count = 0
        self._lock = asyncio.Lock()

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        """
        Subscribe to events of a given type.
        
        Supports wildcards:
        - "agent.*" matches "agent.started", "agent.completed", etc.
        - "*" matches all events
        """
        self._handlers[event_type].append(handler)

    def unsubscribe(self, event_type: str, handler: EventHandler) -> None:
        """Remove a subscription."""
        if event_type in self._handlers:
            self._handlers[event_type] = [
                h for h in self._handlers[event_type] if h != handler
            ]

    async def publish(self, event: Event) -> int:
        """
        Publish an event to all matching subscribers.
        
        Returns the number of handlers invoked.
        """
        async with self._lock:
            self._history.append(event)
            if len(self._history) > self._max_history:
                self._history = self._history[-self._max_history:]
            self._event_count += 1

        handlers_invoked = 0
        matching_handlers = []

        # Exact match
        if event.type in self._handlers:
            matching_handlers.extend(self._handlers[event.type])

        # Wildcard match
        for pattern, handlers in self._handlers.items():
            if pattern == "*":
                matching_handlers.extend(handlers)
            elif pattern.endswith(".*"):
                prefix = pattern[:-2]
                if event.type.startswith(prefix + "."):
                    matching_handlers.extend(handlers)

        # Execute all handlers
        tasks = [handler(event) for handler in matching_handlers]
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            handlers_invoked = sum(1 for r in results if not isinstance(r, Exception))

        return handlers_invoked

    def get_history(
        self,
        event_type: str | None = None,
        source: str | None = None,
        limit: int = 50,
    ) -> list[Event]:
        """Get event history with optional filtering."""
        events = self._history
        
        if event_type:
            events = [e for e in events if e.type == event_type]
        if source:
            events = [e for e in events if e.source == source]
        
        return events[-limit:]

    def get_stats(self) -> dict[str, Any]:
        """Get event bus statistics."""
        type_counts: dict[str, int] = defaultdict(int)
        for event in self._history:
            type_counts[event.type] += 1
        
        return {
            "total_events": self._event_count,
            "history_size": len(self._history),
            "subscriptions": {k: len(v) for k, v in self._handlers.items()},
            "event_types": dict(type_counts),
        }

    def clear_history(self) -> None:
        """Clear event history."""
        self._history.clear()
        self._event_count = 0

    async def replay(
        self,
        events: list[Event] | None = None,
        speed: float = 1.0,
    ) -> int:
        """Replay events for debugging."""
        target_events = events or self._history
        replayed = 0
        
        for event in target_events:
            await self.publish(event)
            replayed += 1
            if speed > 0:
                await asyncio.sleep(0.1 / speed)
        
        return replayed
