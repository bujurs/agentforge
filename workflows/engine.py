"""Workflow execution engine."""

from __future__ import annotations

import asyncio
import time
import uuid
from typing import Any

from core.orchestrator import Orchestrator
from core.task import Task, TaskStatus


class WorkflowEngine:
    """
    High-level workflow execution engine.
    
    Features:
    - Workflow definition and execution
    - Progress tracking
    - Error recovery
    - Result aggregation
    """

    def __init__(self, orchestrator: Orchestrator):
        self.orchestrator = orchestrator
        self._workflows: dict[str, dict[str, Any]] = {}
        self._execution_history: list[dict[str, Any]] = []

    async def execute(self, workflow_def: dict[str, Any]) -> dict[str, Any]:
        """Execute a workflow from definition."""
        workflow_id = str(uuid.uuid4())[:8]
        start_time = time.time()

        # Parse workflow definition
        tasks = self._parse_tasks(workflow_def)
        
        self._workflows[workflow_id] = {
            "id": workflow_id,
            "name": workflow_def.get("name", "Unnamed"),
            "status": "running",
            "tasks": len(tasks),
            "started_at": start_time,
        }

        try:
            result = await self.orchestrator.execute_workflow(tasks)
            
            duration = time.time() - start_time
            self._workflows[workflow_id]["status"] = "completed"
            self._workflows[workflow_id]["duration"] = duration

            execution_record = {
                "workflow_id": workflow_id,
                "name": workflow_def.get("name"),
                "result": result,
                "duration": duration,
                "timestamp": start_time,
            }
            self._execution_history.append(execution_record)

            return execution_record

        except Exception as e:
            self._workflows[workflow_id]["status"] = "failed"
            self._workflows[workflow_id]["error"] = str(e)
            raise

    def _parse_tasks(self, workflow_def: dict[str, Any]) -> list[Task]:
        """Parse workflow definition into Task objects."""
        tasks = []
        
        for task_def in workflow_def.get("tasks", []):
            task = Task(
                title=task_def.get("title", ""),
                description=task_def.get("description", ""),
                dependencies=task_def.get("dependencies", []),
                priority=task_def.get("priority", 0),
                metadata=task_def.get("metadata", {}),
            )
            tasks.append(task)

        return tasks

    def get_workflow_status(self, workflow_id: str) -> dict[str, Any] | None:
        """Get workflow execution status."""
        return self._workflows.get(workflow_id)

    def get_history(self, limit: int = 20) -> list[dict[str, Any]]:
        """Get workflow execution history."""
        return self._execution_history[-limit:]
