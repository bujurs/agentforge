"""Performance metrics collection and analytics."""

from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ExecutionRecord:
    """Record of a single agent execution."""
    agent_id: str
    agent_name: str
    duration: float
    iterations: int
    tokens_used: int
    success: bool
    error: str | None = None
    timestamp: float = field(default_factory=time.time)


class MetricsCollector:
    """
    Collects and aggregates agent performance metrics.
    
    Tracks:
    - Execution counts and success rates
    - Duration statistics (avg, p50, p95, p99)
    - Token usage per agent
    - Error frequencies
    - Throughput over time
    """

    def __init__(self):
        self.records: list[ExecutionRecord] = []
        self._agent_stats: dict[str, dict[str, Any]] = defaultdict(lambda: {
            "executions": 0,
            "successes": 0,
            "failures": 0,
            "total_duration": 0.0,
            "total_tokens": 0,
            "total_iterations": 0,
            "errors": defaultdict(int),
        })

    def record_execution(
        self,
        agent_id: str,
        agent_name: str,
        duration: float,
        iterations: int,
        tokens_used: int,
        success: bool,
        error: str | None = None,
    ) -> None:
        """Record an agent execution."""
        record = ExecutionRecord(
            agent_id=agent_id,
            agent_name=agent_name,
            duration=duration,
            iterations=iterations,
            tokens_used=tokens_used,
            success=success,
            error=error,
        )
        self.records.append(record)

        stats = self._agent_stats[agent_name]
        stats["executions"] += 1
        if success:
            stats["successes"] += 1
        else:
            stats["failures"] += 1
        stats["total_duration"] += duration
        stats["total_tokens"] += tokens_used
        stats["total_iterations"] += iterations
        if error:
            stats["errors"][error[:100]] += 1

    def get_agent_stats(self, agent_name: str) -> dict[str, Any]:
        """Get stats for a specific agent."""
        stats = self._agent_stats.get(agent_name, {})
        if not stats:
            return {}

        executions = stats["executions"]
        return {
            "agent": agent_name,
            "total_executions": executions,
            "success_rate": stats["successes"] / executions if executions else 0,
            "avg_duration": stats["total_duration"] / executions if executions else 0,
            "avg_tokens": stats["total_tokens"] / executions if executions else 0,
            "avg_iterations": stats["total_iterations"] / executions if executions else 0,
            "total_tokens": stats["total_tokens"],
            "errors": dict(stats["errors"]),
        }

    def get_platform_stats(self) -> dict[str, Any]:
        """Get overall platform statistics."""
        total = len(self.records)
        if total == 0:
            return {"total_executions": 0}

        successes = sum(1 for r in self.records if r.success)
        durations = [r.duration for r in self.records]
        tokens = [r.tokens_used for r in self.records]

        return {
            "total_executions": total,
            "success_rate": successes / total,
            "avg_duration": sum(durations) / total,
            "max_duration": max(durations),
            "min_duration": min(durations),
            "total_tokens": sum(tokens),
            "avg_tokens": sum(tokens) / total,
            "agents": list(self._agent_stats.keys()),
            "agent_count": len(self._agent_stats),
        }

    def get_recent_records(self, limit: int = 20) -> list[dict[str, Any]]:
        """Get recent execution records."""
        return [
            {
                "agent": r.agent_name,
                "duration": round(r.duration, 2),
                "tokens": r.tokens_used,
                "success": r.success,
                "timestamp": r.timestamp,
            }
            for r in self.records[-limit:]
        ]
