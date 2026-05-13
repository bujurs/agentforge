"""AgentForge platform settings."""

from __future__ import annotations

from typing import Any


# Server Configuration
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 8090
DEBUG = True

# Orchestrator Configuration
ORCHESTRATOR_CONFIG = {
    "max_concurrent_agents": 10,
    "task_timeout": 300,
    "retry_attempts": 3,
    "enable_parallel": True,
    "max_history": 2000,
}

# Agent Defaults
AGENT_DEFAULTS = {
    "model": "gpt-4",
    "temperature": 0.7,
    "max_tokens": 4096,
    "max_iterations": 10,
    "timeout": 300,
}

# Metrics Configuration
METRICS_CONFIG = {
    "retention_days": 30,
    "export_enabled": True,
    "export_format": "json",
}

# Dashboard Configuration
DASHBOARD_CONFIG = {
    "refresh_interval_ms": 2000,
    "max_events_display": 100,
    "theme": "dark",
}
