"""Workflow scheduling and triggers."""

from __future__ import annotations

import asyncio
import time
from typing import Any, Callable, Awaitable


class WorkflowScheduler:
    """
    Schedule workflow executions.
    
    Features:
    - One-time scheduled execution
    - Recurring schedules (cron-like)
    - Event-triggered execution
    - Priority queuing
    """

    def __init__(self):
        self._scheduled: list[dict[str, Any]] = []
        self._triggers: dict[str, list[Callable]] = {}
        self._running = False

    def schedule_once(self, workflow_fn: Callable, run_at: float, **kwargs) -> str:
        """Schedule a one-time workflow execution."""
        import uuid
        job_id = str(uuid.uuid4())[:8]
        
        self._scheduled.append({
            "id": job_id,
            "type": "once",
            "workflow_fn": workflow_fn,
            "run_at": run_at,
            "kwargs": kwargs,
            "status": "pending",
        })
        
        return job_id

    def schedule_recurring(self, workflow_fn: Callable, interval: float, **kwargs) -> str:
        """Schedule recurring workflow execution."""
        import uuid
        job_id = str(uuid.uuid4())[:8]
        
        self._scheduled.append({
            "id": job_id,
            "type": "recurring",
            "workflow_fn": workflow_fn,
            "interval": interval,
            "next_run": time.time() + interval,
            "kwargs": kwargs,
            "status": "pending",
        })
        
        return job_id

    def on_event(self, event_type: str, callback: Callable) -> None:
        """Register event-triggered workflow."""
        if event_type not in self._triggers:
            self._triggers[event_type] = []
        self._triggers[event_type].append(callback)

    def get_scheduled(self) -> list[dict[str, Any]]:
        """Get all scheduled workflows."""
        return [
            {k: v for k, v in job.items() if k != "workflow_fn"}
            for job in self._scheduled
        ]

    def cancel(self, job_id: str) -> bool:
        """Cancel a scheduled job."""
        for job in self._scheduled:
            if job["id"] == job_id:
                job["status"] = "cancelled"
                return True
        return False
