"""Multi-agent orchestrator — coordinates agent execution."""

from __future__ import annotations

import asyncio
import time
import uuid
from typing import Any

from .agent import Agent, AgentConfig, AgentState
from .event_bus import EventBus, Event
from .task import Task, TaskGraph, TaskStatus
from .metrics import MetricsCollector


class Orchestrator:
    """
    Central orchestration engine managing multiple agents.
    
    Responsibilities:
    - Agent lifecycle management
    - Task decomposition and assignment
    - Parallel execution coordination
    - Result aggregation
    - Error handling and retry logic
    """

    def __init__(self, max_concurrent: int = 5):
        self.id = str(uuid.uuid4())[:8]
        self.event_bus = EventBus(max_history=2000)
        self.metrics = MetricsCollector()
        self.agents: dict[str, Agent] = {}
        self.task_graph = TaskGraph()
        self.max_concurrent = max_concurrent
        self._running = False
        self._active_tasks: dict[str, asyncio.Task] = {}
        self._results: dict[str, Any] = {}

    def register_agent(self, config: AgentConfig, tools: dict[str, Any] | None = None) -> Agent:
        """Register a new agent with the orchestrator."""
        agent = Agent(
            config=config,
            event_bus=self.event_bus,
            metrics=self.metrics,
            tools=tools,
        )
        self.agents[agent.id] = agent
        return agent

    def remove_agent(self, agent_id: str) -> None:
        """Remove an agent."""
        if agent_id in self.agents:
            del self.agents[agent_id]

    async def submit_task(self, task: Task) -> str:
        """Submit a task for orchestration."""
        self.task_graph.add_task(task)
        
        await self.event_bus.publish(Event(
            type="task.submitted",
            source=self.id,
            data={"task_id": task.id, "title": task.title}
        ))
        
        return task.id

    async def execute_workflow(self, tasks: list[Task]) -> dict[str, Any]:
        """
        Execute a workflow of tasks with dependency resolution.
        
        Tasks are executed in topological order, with independent
        tasks running in parallel up to max_concurrent.
        """
        self._running = True
        start_time = time.time()

        # Add all tasks to graph
        for task in tasks:
            self.task_graph.add_task(task)

        await self.event_bus.publish(Event(
            type="workflow.started",
            source=self.id,
            data={"task_count": len(tasks)}
        ))

        results = {}
        try:
            # Get parallel execution groups
            groups = self.task_graph.get_parallel_groups()

            for group_idx, group in enumerate(groups):
                if not self._running:
                    break

                await self.event_bus.publish(Event(
                    type="workflow.group_started",
                    source=self.id,
                    data={"group": group_idx, "tasks": [t.id for t in group]}
                ))

                # Execute group tasks in parallel
                group_tasks = []
                for task in group:
                    agent = self._find_best_agent(task)
                    if agent:
                        task.assigned_agent = agent.name
                        task.start()
                        group_tasks.append(self._execute_single_task(agent, task))
                    else:
                        task.fail("No suitable agent found")
                        results[task.id] = {"error": "No agent available"}

                if group_tasks:
                    group_results = await asyncio.gather(*group_tasks, return_exceptions=True)
                    for task, result in zip(group, group_results):
                        if isinstance(result, Exception):
                            task.fail(str(result))
                            results[task.id] = {"error": str(result)}
                        else:
                            task.complete(result)
                            results[task.id] = result

        except Exception as e:
            await self.event_bus.publish(Event(
                type="workflow.error",
                source=self.id,
                data={"error": str(e)}
            ))
        finally:
            self._running = False

        duration = time.time() - start_time
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        failed = sum(1 for t in tasks if t.status == TaskStatus.FAILED)

        summary = {
            "total_tasks": len(tasks),
            "completed": completed,
            "failed": failed,
            "duration": round(duration, 2),
            "results": results,
            "task_details": [t.to_dict() for t in tasks],
        }

        await self.event_bus.publish(Event(
            type="workflow.completed",
            source=self.id,
            data=summary
        ))

        return summary

    async def _execute_single_task(self, agent: Agent, task: Task) -> dict[str, Any]:
        """Execute a single task with an agent."""
        context = {}
        
        # Gather results from dependencies
        for dep_id in task.dependencies:
            if dep_id in self._results:
                context[dep_id] = self._results[dep_id]

        result = await agent.execute(
            task_description=task.description or task.title,
            context=context if context else None,
        )

        self._results[task.id] = result
        return result

    def _find_best_agent(self, task: Task) -> Agent | None:
        """Find the best available agent for a task."""
        if task.assigned_agent:
            # Task has a specific agent assignment
            for agent in self.agents.values():
                if agent.name == task.assigned_agent and agent.state == AgentState.IDLE:
                    return agent

        # Find idle agent with matching role/tools
        idle_agents = [a for a in self.agents.values() if a.state == AgentState.IDLE]
        if not idle_agents:
            return None

        # Simple matching: prefer agents with relevant role keywords
        task_lower = (task.title + " " + task.description).lower()
        for agent in idle_agents:
            if agent.role.lower() in task_lower:
                return agent

        # Return any idle agent
        return idle_agents[0]

    def stop(self):
        """Stop all running tasks."""
        self._running = False
        for task in self._active_tasks.values():
            task.cancel()

    def get_status(self) -> dict[str, Any]:
        """Get orchestrator status."""
        agent_states = {}
        for agent in self.agents.values():
            state = agent.state.value
            agent_states[state] = agent_states.get(state, 0) + 1

        return {
            "id": self.id,
            "running": self._running,
            "agents": {
                "total": len(self.agents),
                "states": agent_states,
            },
            "tasks": self.task_graph.get_stats(),
            "events": self.event_bus.get_stats(),
            "metrics": self.metrics.get_platform_stats(),
        }
