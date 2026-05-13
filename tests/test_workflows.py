"""Workflow tests."""

import pytest
import asyncio
from workflows.templates import WorkflowTemplates
from workflows.engine import WorkflowEngine
from core.orchestrator import Orchestrator


def test_template_research():
    template = WorkflowTemplates.research_and_write("AI agents")
    assert template["name"].startswith("Research & Write")
    assert len(template["tasks"]) == 4


def test_template_code_review():
    template = WorkflowTemplates.code_review("REST API")
    assert template["name"].startswith("Code Review")
    assert len(template["tasks"]) == 4


def test_template_brainstorm():
    template = WorkflowTemplates.brainstorm("startup ideas")
    assert template["name"].startswith("Brainstorm")
    assert len(template["tasks"]) == 4


@pytest.mark.asyncio
async def test_workflow_engine():
    orchestrator = Orchestrator()
    engine = WorkflowEngine(orchestrator)
    
    template = WorkflowTemplates.research_and_write("test topic")
    result = await engine.execute(template)
    
    assert "workflow_id" in result
    assert "duration" in result
