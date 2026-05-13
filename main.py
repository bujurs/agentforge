"""AgentForge — Multi-Agent Orchestration Platform.

Main entry point: starts FastAPI server with dashboard, REST API, and WebSocket.
"""

from __future__ import annotations

import asyncio
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.responses import HTMLResponse

from core.orchestrator import Orchestrator
from core.agent import AgentConfig
from agents.factory import AgentFactory
from workflows.engine import WorkflowEngine
from api.routes import router as api_router, set_orchestrator, set_workflow_engine
from api.websocket import WebSocketManager
from config.settings import SERVER_HOST, SERVER_PORT

# Initialize FastAPI
app = FastAPI(
    title="AgentForge",
    description="Multi-Agent Orchestration Platform",
    version="2.0.0",
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Initialize core components
orchestrator = Orchestrator(max_concurrent=5)
workflow_engine = WorkflowEngine(orchestrator)
ws_manager = WebSocketManager()

# Set global references for API routes
set_orchestrator(orchestrator)
set_workflow_engine(workflow_engine)

# Register API routes
app.include_router(api_router)


@app.on_event("startup")
async def startup():
    """Initialize agents on startup."""
    factory = AgentFactory(orchestrator.event_bus, orchestrator.metrics)
    
    # Create default agent team
    agents = [
        factory.create("researcher", name="Atlas"),
        factory.create("coder", name="Nexus"),
        factory.create("reviewer", name="Sentinel"),
        factory.create("executor", name="Forge"),
    ]
    
    for agent in agents:
        orchestrator.agents[agent.id] = agent
    
    # Subscribe to events for WebSocket broadcast
    async def broadcast_event(event):
        await ws_manager.broadcast({
            "type": event.type,
            "agent": event.data.get("agent", "System"),
            "message": event.data.get("message", event.data.get("result", "")),
            "timestamp": event.timestamp,
        })
    
    orchestrator.event_bus.subscribe("agent.started", broadcast_event)
    orchestrator.event_bus.subscribe("agent.completed", broadcast_event)
    orchestrator.event_bus.subscribe("agent.tool_used", broadcast_event)
    orchestrator.event_bus.subscribe("workflow.started", broadcast_event)
    orchestrator.event_bus.subscribe("workflow.completed", broadcast_event)
    
    print("\n" + "=" * 60)
    print("  🔱 AgentForge — Multi-Agent Orchestration Platform")
    print("=" * 60)
    print(f"  Dashboard: http://localhost:{SERVER_PORT}")
    print(f"  API Docs:  http://localhost:{SERVER_PORT}/docs")
    print(f"  Agents:    {len(orchestrator.agents)} registered")
    print("=" * 60 + "\n")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Serve the main dashboard."""
    return templates.TemplateResponse(request, "dashboard.html")


@app.websocket("/ws/agents")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time agent updates."""
    client_id = str(id(websocket))
    await ws_manager.connect(websocket, client_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            # Handle client messages if needed
    except WebSocketDisconnect:
        ws_manager.disconnect(client_id)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agents": len(orchestrator.agents),
        "version": "2.0.0",
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=False,
        log_level="info",
    )
