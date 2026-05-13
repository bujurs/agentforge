"""REST API routes for AgentForge."""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api")

# These will be set by main.py
orchestrator = None
workflow_engine = None


class CreateAgentRequest(BaseModel):
    preset: str = "researcher"
    name: str | None = None
    tools: list[str] | None = None


class SubmitTaskRequest(BaseModel):
    title: str
    description: str = ""
    priority: int = 0
    assigned_agent: str | None = None
    dependencies: list[str] = []


class RunWorkflowRequest(BaseModel):
    template: str = "research_and_write"
    params: dict[str, Any] = {}


def set_orchestrator(orch):
    global orchestrator
    orchestrator = orch


def set_workflow_engine(engine):
    global workflow_engine
    workflow_engine = engine


@router.get("/status")
async def get_status():
    """Get platform status."""
    if not orchestrator:
        return {"status": "initializing"}
    return orchestrator.get_status()


@router.get("/agents")
async def list_agents():
    """List all registered agents."""
    if not orchestrator:
        return {"agents": []}
    return {"agents": [agent.to_dict() for agent in orchestrator.agents.values()]}


@router.post("/agents")
async def create_agent(request: CreateAgentRequest):
    """Create a new agent."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    from agents.factory import AgentFactory
    factory = AgentFactory(orchestrator.event_bus, orchestrator.metrics)
    
    try:
        agent = factory.create(
            preset=request.preset,
            name=request.name,
        )
        orchestrator.agents[agent.id] = agent
        return {"agent": agent.to_dict(), "message": "Agent created"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/agents/{agent_id}")
async def remove_agent(agent_id: str):
    """Remove an agent."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    orchestrator.remove_agent(agent_id)
    return {"message": "Agent removed"}


@router.post("/tasks")
async def submit_task(request: SubmitTaskRequest):
    """Submit a task for orchestration."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="Orchestrator not initialized")
    
    from core.task import Task
    task = Task(
        title=request.title,
        description=request.description,
        priority=request.priority,
        assigned_agent=request.assigned_agent,
        dependencies=request.dependencies,
    )
    
    task_id = await orchestrator.submit_task(task)
    return {"task_id": task_id, "message": "Task submitted"}


@router.get("/tasks")
async def list_tasks():
    """List all tasks."""
    if not orchestrator:
        return {"tasks": []}
    
    tasks = [t.to_dict() for t in orchestrator.task_graph.tasks.values()]
    return {"tasks": tasks}


@router.post("/workflows/run")
async def run_workflow(request: RunWorkflowRequest):
    """Run a workflow template."""
    if not workflow_engine:
        raise HTTPException(status_code=503, detail="Workflow engine not initialized")
    
    from workflows.templates import WorkflowTemplates
    templates = WorkflowTemplates.get_all()
    
    if request.template not in templates:
        raise HTTPException(status_code=400, detail=f"Unknown template: {request.template}")
    
    template_fn = templates[request.template]
    
    # Get first param as topic/description
    topic = list(request.params.values())[0] if request.params else "Default topic"
    workflow_def = template_fn(topic)
    
    result = await workflow_engine.execute(workflow_def)
    return result


@router.get("/workflows")
async def list_workflows():
    """List workflow templates."""
    return {
        "templates": [
            {"name": "research_and_write", "description": "Research a topic and write a report"},
            {"name": "code_review", "description": "Generate, review, and test code"},
            {"name": "brainstorm", "description": "Multi-agent brainstorming"},
        ]
    }


@router.get("/metrics")
async def get_metrics():
    """Get performance metrics."""
    if not orchestrator:
        return {"metrics": {}}
    return {
        "platform": orchestrator.metrics.get_platform_stats(),
        "recent": orchestrator.metrics.get_recent_records(limit=20),
    }


@router.get("/events")
async def get_events(limit: int = 50, event_type: str | None = None):
    """Get event history."""
    if not orchestrator:
        return {"events": []}
    
    events = orchestrator.event_bus.get_history(event_type=event_type, limit=limit)
    return {
        "events": [
            {
                "id": e.id,
                "type": e.type,
                "source": e.source,
                "data": e.data,
                "timestamp": e.timestamp,
            }
            for e in events
        ]
    }
