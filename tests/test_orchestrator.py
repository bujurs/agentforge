"""Orchestrator tests."""

import pytest
import asyncio
from core.orchestrator import Orchestrator
from core.agent import AgentConfig
from core.task import Task


@pytest.fixture
def orchestrator():
    return Orchestrator(max_concurrent=3)


def test_orchestrator_creation(orchestrator):
    assert orchestrator.max_concurrent == 3
    assert len(orchestrator.agents) == 0


def test_agent_registration(orchestrator):
    config = AgentConfig(name="Test", role="Tester")
    agent = orchestrator.register_agent(config)
    assert agent.id in orchestrator.agents


def test_agent_removal(orchestrator):
    config = AgentConfig(name="Test", role="Tester")
    agent = orchestrator.register_agent(config)
    orchestrator.remove_agent(agent.id)
    assert agent.id not in orchestrator.agents


@pytest.mark.asyncio
async def test_workflow_execution(orchestrator):
    config = AgentConfig(name="Test", role="Tester", max_iterations=2)
    orchestrator.register_agent(config)
    
    tasks = [
        Task(title="Task 1", description="First task"),
        Task(title="Task 2", description="Second task"),
    ]
    
    result = await orchestrator.execute_workflow(tasks)
    assert result["total_tasks"] == 2
    assert "completed" in result
