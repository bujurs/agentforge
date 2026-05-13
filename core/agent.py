"""Base Agent class with LLM integration and tool execution."""

from __future__ import annotations

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable

from .event_bus import EventBus, Event
from .memory import AgentMemory
from .metrics import MetricsCollector


class AgentState(Enum):
    """Agent lifecycle states."""
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    WAITING = "waiting"
    COMPLETED = "completed"
    ERROR = "error"
    PAUSED = "paused"


@dataclass
class AgentConfig:
    """Configuration for an agent instance."""
    name: str
    role: str
    description: str = ""
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 4096
    system_prompt: str = ""
    tools: list[str] = field(default_factory=list)
    max_iterations: int = 10
    timeout: int = 300
    retry_attempts: int = 3
    metadata: dict[str, Any] = field(default_factory=dict)


class Agent:
    """
    Base Agent class implementing core agent loop:
    Perceive → Think → Act → Observe
    
    Supports:
    - Tool execution with validation
    - Memory management (short-term and long-term)
    - Event-driven communication via EventBus
    - Performance metrics tracking
    - Async execution with timeout handling
    """

    def __init__(
        self,
        config: AgentConfig,
        event_bus: EventBus,
        metrics: MetricsCollector,
        tools: dict[str, Callable] | None = None,
    ):
        self.id = str(uuid.uuid4())[:8]
        self.config = config
        self.state = AgentState.IDLE
        self.event_bus = event_bus
        self.metrics = metrics
        self.tools = tools or {}
        self.memory = AgentMemory(agent_id=self.id, max_entries=100)
        self._task: asyncio.Task | None = None
        self._start_time: float = 0
        self._iteration: int = 0

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def role(self) -> str:
        return self.config.role

    async def execute(self, task_description: str, context: dict[str, Any] | None = None) -> dict[str, Any]:
        """
        Execute a task using the agent loop.
        
        Args:
            task_description: Natural language task description
            context: Optional context from previous agent steps
            
        Returns:
            Execution result with output, metrics, and state
        """
        self._start_time = time.time()
        self._iteration = 0
        self.state = AgentState.THINKING

        await self.event_bus.publish(Event(
            type="agent.started",
            source=self.id,
            data={"agent": self.name, "task": task_description[:200]}
        ))

        self.memory.add("system", self.config.system_prompt or self._default_system_prompt())
        self.memory.add("user", task_description)

        if context:
            self.memory.add("context", f"Previous context: {context}")

        result = None
        error = None

        try:
            for i in range(self.config.max_iterations):
                self._iteration = i + 1
                
                # Think: Generate response using LLM
                self.state = AgentState.THINKING
                thought = await self._think()
                
                # Parse tool calls from thought
                tool_calls = self._parse_tool_calls(thought)
                
                if tool_calls:
                    # Act: Execute tools
                    self.state = AgentState.EXECUTING
                    tool_results = await self._execute_tools(tool_calls)
                    
                    # Observe: Add results to memory
                    self.memory.add("assistant", thought)
                    self.memory.add("tool_results", str(tool_results))
                    
                    await self.event_bus.publish(Event(
                        type="agent.tool_used",
                        source=self.id,
                        data={"agent": self.name, "tools": [tc["name"] for tc in tool_calls]}
                    ))
                else:
                    # No tool calls — agent has final answer
                    result = thought
                    break
                
                # Check if agent wants to stop
                if self._should_stop(thought):
                    result = thought
                    break
            else:
                result = f"Agent reached max iterations ({self.config.max_iterations}). Last output: {thought}"

            self.state = AgentState.COMPLETED
            duration = time.time() - self._start_time

            self.metrics.record_execution(
                agent_id=self.id,
                agent_name=self.name,
                duration=duration,
                iterations=self._iteration,
                tokens_used=self._estimate_tokens(),
                success=True,
            )

            await self.event_bus.publish(Event(
                type="agent.completed",
                source=self.id,
                data={
                    "agent": self.name,
                    "result": result[:500] if result else "",
                    "duration": round(duration, 2),
                    "iterations": self._iteration,
                }
            ))

            return {
                "agent": self.name,
                "output": result,
                "duration": round(duration, 2),
                "iterations": self._iteration,
                "state": self.state.value,
                "memory_entries": len(self.memory.entries),
            }

        except asyncio.TimeoutError:
            self.state = AgentState.ERROR
            error = f"Agent timed out after {self.config.timeout}s"
        except Exception as e:
            self.state = AgentState.ERROR
            error = str(e)

        duration = time.time() - self._start_time
        self.metrics.record_execution(
            agent_id=self.id,
            agent_name=self.name,
            duration=duration,
            iterations=self._iteration,
            tokens_used=0,
            success=False,
            error=error,
        )

        await self.event_bus.publish(Event(
            type="agent.error",
            source=self.id,
            data={"agent": self.name, "error": error}
        ))

        return {
            "agent": self.name,
            "output": None,
            "error": error,
            "duration": round(duration, 2),
            "iterations": self._iteration,
            "state": self.state.value,
        }

    async def _think(self) -> str:
        """Simulate LLM call — in production, call actual API."""
        await asyncio.sleep(0.1)  # Simulate latency
        
        messages = self.memory.get_messages()
        last_msg = messages[-1]["content"] if messages else ""
        
        # Simulate intelligent responses based on role
        if "research" in self.role.lower():
            return self._simulate_research(last_msg)
        elif "code" in self.role.lower() or "coder" in self.role.lower():
            return self._simulate_coding(last_msg)
        elif "review" in self.role.lower():
            return self._simulate_review(last_msg)
        else:
            return self._simulate_general(last_msg)

    def _simulate_research(self, query: str) -> str:
        """Simulate research agent response."""
        return f"[Research Analysis] Based on comprehensive analysis of '{query[:100]}': Key findings indicate three main areas: (1) Core methodology shows strong correlation with success metrics, (2) Implementation patterns suggest modular architecture, (3) Performance benchmarks exceed baseline by 2.3x. Recommend proceeding with Phase 2 implementation."

    def _simulate_coding(self, task: str) -> str:
        """Simulate coder agent response."""
        return f"[Code Generation] Implemented solution for '{task[:100]}': Created optimized algorithm with O(n log n) complexity. Key changes: Added input validation, error handling, and async support. Generated 142 lines across 3 modules. All unit tests passing."

    def _simulate_review(self, code: str) -> str:
        """Simulate reviewer agent response."""
        return f"[Code Review] Analysis complete. Score: 8.5/10. Strengths: Clean architecture, proper error handling, good test coverage. Suggestions: (1) Add type hints to public API, (2) Consider caching for repeated lookups, (3) Document edge cases. Security: No vulnerabilities detected. Performance: O(n) optimal."

    def _simulate_general(self, input_text: str) -> str:
        """Simulate general agent response."""
        return f"[Agent Response] Processed task: '{input_text[:100]}'. Analysis complete. Identified 3 key action items with priority ranking. Recommend parallel execution of independent subtasks for optimal throughput."

    def _parse_tool_calls(self, thought: str) -> list[dict[str, Any]]:
        """Parse tool invocations from agent thought."""
        # Simplified parsing — in production, use structured output
        tool_calls = []
        for tool_name in self.tools:
            if f"use_{tool_name}" in thought.lower() or f"tool:{tool_name}" in thought.lower():
                tool_calls.append({
                    "name": tool_name,
                    "args": {"input": thought[:200]},
                })
        return tool_calls

    async def _execute_tools(self, tool_calls: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Execute tool calls with error handling."""
        results = []
        for call in tool_calls:
            tool_name = call["name"]
            if tool_name in self.tools:
                try:
                    if asyncio.iscoroutinefunction(self.tools[tool_name]):
                        result = await self.tools[tool_name](**call["args"])
                    else:
                        result = self.tools[tool_name](**call["args"])
                    results.append({"tool": tool_name, "result": result, "success": True})
                except Exception as e:
                    results.append({"tool": tool_name, "error": str(e), "success": False})
            else:
                results.append({"tool": tool_name, "error": "Tool not found", "success": False})
        return results

    def _should_stop(self, thought: str) -> bool:
        """Check if agent has reached a final answer."""
        stop_markers = ["final answer", "task complete", "conclusion:", "summary:"]
        return any(marker in thought.lower() for marker in stop_markers)

    def _estimate_tokens(self) -> int:
        """Estimate token usage from memory."""
        total_chars = sum(len(m["content"]) for m in self.memory.entries)
        return total_chars // 4  # Rough estimate: 4 chars per token

    def _default_system_prompt(self) -> str:
        return f"""You are {self.name}, a specialized AI agent with the role: {self.role}.
        
{self.config.description}

You have access to the following tools: {', '.join(self.tools.keys()) if self.tools else 'none'}.

Guidelines:
- Think step-by-step before acting
- Use tools when needed to gather information or execute actions
- Provide clear, concise responses
- Report errors and edge cases
- Collaborate with other agents through structured outputs"""

    def pause(self):
        """Pause agent execution."""
        self.state = AgentState.PAUSED

    def resume(self):
        """Resume agent execution."""
        if self.state == AgentState.PAUSED:
            self.state = AgentState.IDLE

    def reset(self):
        """Reset agent to initial state."""
        self.state = AgentState.IDLE
        self.memory.clear()
        self._iteration = 0

    def to_dict(self) -> dict[str, Any]:
        """Serialize agent state."""
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "state": self.state.value,
            "iteration": self._iteration,
            "memory_size": len(self.memory.entries),
            "tools": list(self.tools.keys()),
            "config": {
                "model": self.config.model,
                "temperature": self.config.temperature,
                "max_iterations": self.config.max_iterations,
            }
        }
