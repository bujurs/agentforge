"""Agent unit tests."""

import pytest
import asyncio
from core.agent import Agent, AgentConfig, AgentState
from core.event_bus import EventBus
from core.metrics import MetricsCollector


@pytest.fixture
def event_bus():
    return EventBus()


@pytest.fixture
def metrics():
    return MetricsCollector()


@pytest.fixture
def agent(event_bus, metrics):
    config = AgentConfig(
        name="TestAgent",
        role="Tester",
        description="Test agent",
        max_iterations=3,
    )
    return Agent(config=config, event_bus=event_bus, metrics=metrics)


def test_agent_creation(agent):
    assert agent.name == "TestAgent"
    assert agent.role == "Tester"
    assert agent.state == AgentState.IDLE


def test_agent_state_transitions(agent):
    assert agent.state == AgentState.IDLE
    agent.pause()
    assert agent.state == AgentState.PAUSED
    agent.resume()
    assert agent.state == AgentState.IDLE


@pytest.mark.asyncio
async def test_agent_execution(agent):
    result = await agent.execute("Test task")
    assert result["agent"] == "TestAgent"
    assert result["state"] == "completed"
    assert result["output"] is not None


def test_agent_serialization(agent):
    data = agent.to_dict()
    assert data["name"] == "TestAgent"
    assert data["role"] == "Tester"
    assert "id" in data
