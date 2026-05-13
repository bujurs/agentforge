"""Agent factory with preset configurations."""

from __future__ import annotations

from typing import Any

from core.agent import Agent, AgentConfig
from core.event_bus import EventBus
from core.metrics import MetricsCollector
from .research_agent import ResearchAgent
from .coder_agent import CoderAgent
from .reviewer_agent import ReviewerAgent
from .executor_agent import ExecutorAgent


class AgentFactory:
    """
    Factory for creating pre-configured agents.
    
    Presets:
    - researcher: Web research and analysis
    - coder: Code generation and debugging
    - reviewer: Code review and QA
    - executor: Task execution and validation
    - custom: User-defined configuration
    """

    PRESETS = {
        "researcher": {
            "role": "Research Analyst",
            "description": "Specialized in web research, data gathering, and analysis. Summarizes findings and provides actionable insights.",
            "model": "gpt-4",
            "temperature": 0.3,
            "max_iterations": 8,
            "system_prompt": "You are a research analyst. Gather information systematically, verify facts from multiple sources, and provide structured summaries with citations.",
        },
        "coder": {
            "role": "Software Engineer",
            "description": "Expert in code generation, debugging, and optimization. Writes clean, well-documented code with proper error handling.",
            "model": "gpt-4",
            "temperature": 0.2,
            "max_iterations": 12,
            "system_prompt": "You are a senior software engineer. Write production-quality code with type hints, docstrings, error handling, and comprehensive tests. Follow best practices and design patterns.",
        },
        "reviewer": {
            "role": "Code Reviewer",
            "description": "Performs thorough code reviews checking for bugs, security issues, performance problems, and style consistency.",
            "model": "gpt-4",
            "temperature": 0.1,
            "max_iterations": 5,
            "system_prompt": "You are a code reviewer. Analyze code for: (1) correctness and bugs, (2) security vulnerabilities, (3) performance issues, (4) code style and readability, (5) test coverage. Provide specific, actionable feedback.",
        },
        "executor": {
            "role": "Task Executor",
            "description": "Executes tasks, runs code, validates results, and reports status with detailed logs.",
            "model": "gpt-4",
            "temperature": 0.1,
            "max_iterations": 6,
            "system_prompt": "You are a task executor. Run code, validate outputs against expected results, handle errors gracefully, and provide detailed execution logs.",
        },
    }

    def __init__(self, event_bus: EventBus, metrics: MetricsCollector):
        self.event_bus = event_bus
        self.metrics = metrics

    def create(
        self,
        preset: str = "researcher",
        name: str | None = None,
        tools: dict[str, Any] | None = None,
        **kwargs,
    ) -> Agent:
        """Create an agent from a preset configuration."""
        if preset not in self.PRESETS:
            raise ValueError(f"Unknown preset: {preset}. Available: {list(self.PRESETS.keys())}")

        config_dict = self.PRESETS[preset].copy()
        if name:
            config_dict["name"] = name
        else:
            config_dict["name"] = f"{preset}-{id(self) % 1000:03d}"
        
        config_dict.update(kwargs)
        config = AgentConfig(**config_dict)

        agent_classes = {
            "researcher": ResearchAgent,
            "coder": CoderAgent,
            "reviewer": ReviewerAgent,
            "executor": ExecutorAgent,
        }

        agent_class = agent_classes.get(preset, Agent)
        return agent_class(
            config=config,
            event_bus=self.event_bus,
            metrics=self.metrics,
            tools=tools,
        )

    def create_team(self, team_config: list[dict[str, Any]]) -> list[Agent]:
        """Create a team of agents from configurations."""
        agents = []
        for cfg in team_config:
            preset = cfg.pop("preset", "researcher")
            agent = self.create(preset=preset, **cfg)
            agents.append(agent)
        return agents

    def get_available_presets(self) -> dict[str, str]:
        """Get available agent presets with descriptions."""
        return {name: cfg["description"] for name, cfg in self.PRESETS.items()}
