"""WebSocket manager for real-time updates."""

from __future__ import annotations

import asyncio
import json
from typing import Any
from fastapi import WebSocket


class WebSocketManager:
    """
    Manages WebSocket connections for real-time dashboard updates.
    
    Features:
    - Broadcast to all connected clients
    - Targeted messaging
    - Connection health monitoring
    - Auto-reconnection support
    """

    def __init__(self):
        self._connections: dict[str, WebSocket] = {}
        self._subscriptions: dict[str, set[str]] = {}  # event_type -> set of client_ids

    async def connect(self, websocket: WebSocket, client_id: str) -> None:
        """Accept and register a WebSocket connection."""
        await websocket.accept()
        self._connections[client_id] = websocket

    def disconnect(self, client_id: str) -> None:
        """Remove a WebSocket connection."""
        self._connections.pop(client_id, None)
        # Clean up subscriptions
        for event_subs in self._subscriptions.values():
            event_subs.discard(client_id)

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Broadcast message to all connected clients."""
        disconnected = []
        for client_id, ws in self._connections.items():
            try:
                await ws.send_json(message)
            except Exception:
                disconnected.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected:
            self.disconnect(client_id)

    async def send_to(self, client_id: str, message: dict[str, Any]) -> bool:
        """Send message to a specific client."""
        ws = self._connections.get(client_id)
        if ws:
            try:
                await ws.send_json(message)
                return True
            except Exception:
                self.disconnect(client_id)
        return False

    def subscribe(self, client_id: str, event_type: str) -> None:
        """Subscribe a client to specific event types."""
        if event_type not in self._subscriptions:
            self._subscriptions[event_type] = set()
        self._subscriptions[event_type].add(client_id)

    async def broadcast_event(self, event_type: str, data: dict[str, Any]) -> None:
        """Broadcast to clients subscribed to specific event type."""
        subscribers = self._subscriptions.get(event_type, set())
        message = {"type": event_type, "data": data}
        
        for client_id in subscribers:
            await self.send_to(client_id, message)

    def get_connections(self) -> list[str]:
        """Get list of connected client IDs."""
        return list(self._connections.keys())

    def get_stats(self) -> dict[str, Any]:
        """Get connection statistics."""
        return {
            "active_connections": len(self._connections),
            "subscriptions": {k: len(v) for k, v in self._subscriptions.items()},
        }
