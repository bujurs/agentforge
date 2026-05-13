"""Task management with decomposition and dependency resolution."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from collections import defaultdict, deque


class TaskStatus(Enum):
    """Task lifecycle states."""
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"


@dataclass
class Task:
    """Represents a unit of work in the orchestration system."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    description: str = ""
    status: TaskStatus = TaskStatus.PENDING
    assigned_agent: str | None = None
    dependencies: list[str] = field(default_factory=list)
    subtasks: list[str] = field(default_factory=list)
    parent_id: str | None = None
    priority: int = 0
    result: Any = None
    error: str | None = None
    created_at: float = field(default_factory=time.time)
    started_at: float | None = None
    completed_at: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    max_retries: int = 3
    retry_count: int = 0

    @property
    def duration(self) -> float | None:
        if self.started_at and self.completed_at:
            return self.completed_at - self.started_at
        return None

    def start(self):
        self.status = TaskStatus.RUNNING
        self.started_at = time.time()

    def complete(self, result: Any = None):
        self.status = TaskStatus.COMPLETED
        self.result = result
        self.completed_at = time.time()

    def fail(self, error: str):
        self.status = TaskStatus.FAILED
        self.error = error
        self.completed_at = time.time()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description[:200],
            "status": self.status.value,
            "assigned_agent": self.assigned_agent,
            "dependencies": self.dependencies,
            "subtasks": self.subtasks,
            "parent_id": self.parent_id,
            "priority": self.priority,
            "duration": self.duration,
            "retry_count": self.retry_count,
        }


class TaskGraph:
    """
    Directed Acyclic Graph (DAG) for task dependency management.
    
    Supports:
    - Topological sorting for execution order
    - Cycle detection
    - Parallel task identification
    - Dynamic task addition
    """

    def __init__(self):
        self.tasks: dict[str, Task] = {}
        self._adjacency: dict[str, set[str]] = defaultdict(set)
        self._reverse: dict[str, set[str]] = defaultdict(set)

    def add_task(self, task: Task) -> None:
        """Add a task to the graph."""
        self.tasks[task.id] = task
        for dep_id in task.dependencies:
            self._adjacency[dep_id].add(task.id)
            self._reverse[task.id].add(dep_id)

    def remove_task(self, task_id: str) -> None:
        """Remove a task and its edges."""
        if task_id in self.tasks:
            del self.tasks[task_id]
            # Clean up edges
            for dep in self._reverse.get(task_id, set()):
                self._adjacency[dep].discard(task_id)
            for child in self._adjacency.get(task_id, set()):
                self._reverse[child].discard(task_id)
            self._reverse.pop(task_id, None)
            self._adjacency.pop(task_id, None)

    def get_ready_tasks(self) -> list[Task]:
        """Get tasks whose dependencies are all completed."""
        ready = []
        for task_id, task in self.tasks.items():
            if task.status != TaskStatus.PENDING:
                continue
            
            deps_met = all(
                self.tasks[dep].status == TaskStatus.COMPLETED
                for dep in self._reverse.get(task_id, set())
                if dep in self.tasks
            )
            
            if deps_met:
                ready.append(task)
        
        return sorted(ready, key=lambda t: t.priority, reverse=True)

    def get_parallel_groups(self) -> list[list[Task]]:
        """
        Group tasks into parallel execution batches.
        Tasks in the same group have no dependencies on each other.
        """
        groups = []
        remaining = set(self.tasks.keys())
        completed = set()
        
        while remaining:
            # Find tasks with all deps in completed set
            batch = []
            for task_id in list(remaining):
                task = self.tasks[task_id]
                deps = self._reverse.get(task_id, set())
                if deps.issubset(completed):
                    batch.append(task)
            
            if not batch:
                # Cycle detected or blocked tasks
                break
            
            groups.append(sorted(batch, key=lambda t: t.priority, reverse=True))
            for task in batch:
                remaining.discard(task.id)
                completed.add(task.id)
        
        return groups

    def has_cycle(self) -> bool:
        """Detect cycles using DFS."""
        WHITE, GRAY, BLACK = 0, 1, 2
        colors = {tid: WHITE for tid in self.tasks}
        
        def dfs(node: str) -> bool:
            colors[node] = GRAY
            for neighbor in self._adjacency.get(node, set()):
                if colors.get(neighbor) == GRAY:
                    return True
                if colors.get(neighbor) == WHITE and dfs(neighbor):
                    return True
            colors[node] = BLACK
            return False
        
        return any(dfs(tid) for tid in self.tasks if colors[tid] == WHITE)

    def topological_sort(self) -> list[Task]:
        """Get topologically sorted execution order."""
        in_degree = defaultdict(int)
        for task_id in self.tasks:
            in_degree[task_id] = len(self._reverse.get(task_id, set()))
        
        queue = deque(tid for tid, deg in in_degree.items() if deg == 0)
        result = []
        
        while queue:
            task_id = queue.popleft()
            result.append(self.tasks[task_id])
            for child in self._adjacency.get(task_id, set()):
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    queue.append(child)
        
        return result

    def get_stats(self) -> dict[str, Any]:
        """Get graph statistics."""
        status_counts = defaultdict(int)
        for task in self.tasks.values():
            status_counts[task.status.value] += 1
        
        return {
            "total_tasks": len(self.tasks),
            "status_counts": dict(status_counts),
            "parallel_groups": len(self.get_parallel_groups()),
            "has_cycle": self.has_cycle(),
        }
