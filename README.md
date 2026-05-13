# 🔱 AgentForge — Multi-Agent Orchestration Platform

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Agents](https://img.shields.io/badge/Agents-Unlimited-orange)
![Status](https://img.shields.io/badge/Status-Production--Ready-brightgreen)

> **Create, configure, and orchestrate multiple AI agents that collaborate in real-time to solve complex tasks.**

AgentForge is a production-grade multi-agent orchestration platform that enables you to:
- 🤖 **Build Custom Agents** — Configure agents with unique roles, tools, and capabilities
- 🔄 **Orchestrate Workflows** — Design complex multi-step workflows with agent collaboration
- 📊 **Real-time Monitoring** — Watch agents communicate and collaborate in real-time
- 🧠 **Task Decomposition** — Automatically break complex tasks into subtasks
- ⚡ **Parallel Execution** — Run independent agent tasks concurrently
- 📈 **Performance Analytics** — Track agent performance, token usage, and latency

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AgentForge Dashboard                  │
├─────────────────────────────────────────────────────────┤
│                    FastAPI Backend (REST + WS)           │
├─────────────────────────────────────────────────────────┤
│              Orchestration Engine (EventBus)             │
├──────────┬──────────┬──────────┬──────────┬─────────────┤
│ Research │  Coder   │ Reviewer │ Executor │   Custom    │
│  Agent   │  Agent   │  Agent   │  Agent   │   Agents    │
├──────────┴──────────┴──────────┴──────────┴─────────────┤
│              Tool Registry & Execution Layer             │
├─────────────────────────────────────────────────────────┤
│    LLM Providers │ Vector Store │ SQLite │ File System   │
└─────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the platform
python main.py

# Open dashboard
open http://localhost:8090
```

## 📁 Project Structure

```
agentforge/
├── core/
│   ├── __init__.py
│   ├── agent.py          # Base agent class with LLM integration
│   ├── orchestrator.py   # Multi-agent orchestration engine
│   ├── event_bus.py      # Pub/sub event system for agent communication
│   ├── task.py           # Task decomposition and management
│   ├── memory.py         # Agent memory and context management
│   └── metrics.py        # Performance tracking and analytics
├── agents/
│   ├── __init__.py
│   ├── research_agent.py # Web research and information gathering
│   ├── coder_agent.py    # Code generation and analysis
│   ├── reviewer_agent.py # Code review and quality assurance
│   ├── executor_agent.py # Task execution and validation
│   └── factory.py        # Agent factory with preset configurations
├── tools/
│   ├── __init__.py
│   ├── base.py           # Base tool class with validation
│   ├── web_search.py     # Web search tool
│   ├── code_exec.py      # Safe code execution sandbox
│   ├── file_ops.py       # File read/write operations
│   └── registry.py       # Tool registry and discovery
├── workflows/
│   ├── __init__.py
│   ├── engine.py         # Workflow execution engine
│   ├── templates.py      # Pre-built workflow templates
│   └── scheduler.py      # Workflow scheduling and triggers
├── api/
│   ├── __init__.py
│   ├── routes.py         # REST API endpoints
│   ├── websocket.py      # WebSocket for real-time updates
│   └── middleware.py     # Auth, rate limiting, logging
├── static/
│   ├── css/style.css     # Dark theme dashboard styles
│   └── js/app.js         # Interactive dashboard JavaScript
├── templates/
│   └── dashboard.html    # Main dashboard template
├── config/
│   └── settings.py       # Platform configuration
├── tests/
│   ├── test_agents.py    # Agent unit tests
│   ├── test_orchestrator.py
│   └── test_workflows.py
├── main.py               # Application entry point
├── demo.py               # Interactive demo script
├── requirements.txt
└── README.md
```

## 🎯 Features

### Multi-Agent Orchestration
- **Event-Driven Architecture** — Agents communicate via pub/sub event bus
- **Dynamic Agent Creation** — Create agents on-the-fly with custom configurations
- **Task Decomposition** — Break complex tasks into manageable subtasks
- **Dependency Resolution** — Automatic execution order based on task dependencies

### Built-in Agent Types
| Agent | Role | Capabilities |
|-------|------|-------------|
| 🔍 Researcher | Information gathering | Web search, summarization, fact-checking |
| 💻 Coder | Code generation | Write, refactor, debug code |
| 📝 Reviewer | Quality assurance | Code review, security audit, best practices |
| ⚡ Executor | Task execution | Run code, validate results, report status |

### Real-time Dashboard
- **Agent Status** — Live view of all active agents and their states
- **Message Flow** — Visualize inter-agent communication
- **Task Progress** — Track workflow execution in real-time
- **Performance Metrics** — Token usage, latency, success rates

## 🔧 Configuration

```python
# config/settings.py
ORCHESTRATOR_CONFIG = {
    "max_concurrent_agents": 10,
    "task_timeout": 300,
    "retry_attempts": 3,
    "enable_parallel": True,
}
```

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/agents` | List all agents |
| POST | `/api/agents` | Create new agent |
| POST | `/api/tasks` | Submit task for orchestration |
| GET | `/api/workflows` | List workflow templates |
| POST | `/api/workflows/{id}/run` | Execute workflow |
| WS | `/ws/agents` | Real-time agent updates |

## 🧪 Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=core --cov=agents
```

## 📄 License

MIT License — Build amazing things with multi-agent systems!

---

**Built with ❤️ for the AI Agent Community**
