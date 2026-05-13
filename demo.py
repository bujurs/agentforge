"""AgentForge Demo — Interactive demonstration of multi-agent orchestration.

Run this script to see agents collaborate on a complex task.
"""

from __future__ import annotations

import asyncio
import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.live import Live
from rich.layout import Layout

from core.orchestrator import Orchestrator
from core.task import Task
from agents.factory import AgentFactory
from workflows.engine import WorkflowEngine
from workflows.templates import WorkflowTemplates


console = Console()


async def run_demo():
    """Run an interactive multi-agent demo."""
    
    # Header
    console.print()
    console.print(Panel.fit(
        "[bold cyan]🔱 AgentForge — Multi-Agent Orchestration Demo[/]
"
        "[dim]Watch AI agents collaborate in real-time[/]",
        border_style="cyan",
    ))
    console.print()

    # Initialize
    orchestrator = Orchestrator(max_concurrent=5)
    factory = AgentFactory(orchestrator.event_bus, orchestrator.metrics)
    workflow_engine = WorkflowEngine(orchestrator)

    # Create agents
    console.print("[bold]🤖 Initializing Agent Fleet...[/]")
    
    agents = {
        "atlas": factory.create("researcher", name="Atlas"),
        "nexus": factory.create("coder", name="Nexus"),
        "sentinel": factory.create("reviewer", name="Sentinel"),
        "forge": factory.create("executor", name="Forge"),
    }

    for name, agent in agents.items():
        orchestrator.agents[agent.id] = agent
        console.print(f"  ✓ [cyan]{agent.name}[/] — {agent.role}")

    console.print()

    # Display agent table
    table = Table(title="Agent Fleet", show_header=True, header_style="bold magenta")
    table.add_column("Agent", style="cyan")
    table.add_column("Role")
    table.add_column("State")
    table.add_column("Tools")
    
    for agent in agents.values():
        table.add_row(
            agent.name,
            agent.role,
            f"[green]{agent.state.value}[/]",
            str(len(agent.tools)),
        )
    
    console.print(table)
    console.print()

    # Run workflow
    console.print("[bold]⚡ Executing Workflow: Research & Write[/]")
    console.print("[dim]Task: 'Analyze multi-agent orchestration patterns'[/]")
    console.print()

    workflow_def = WorkflowTemplates.research_and_write("Analyze multi-agent orchestration patterns in modern AI systems")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Executing workflow...", total=None)
        
        result = await workflow_engine.execute(workflow_def)
        
        progress.update(task, completed=True)

    console.print()

    # Display results
    console.print(Panel.fit(
        f"[bold green]✅ Workflow Complete![/]

"
        f"Total Tasks: {result['result']['total_tasks']}
"
        f"Completed: {result['result']['completed']}
"
        f"Failed: {result['result']['failed']}
"
        f"Duration: {result['duration']}s",
        border_style="green",
    ))

    # Show task details
    console.print()
    table = Table(title="Task Results", show_header=True, header_style="bold magenta")
    table.add_column("Task")
    table.add_column("Status")
    table.add_column("Agent")
    table.add_column("Duration")
    
    for task_detail in result['result'].get('task_details', []):
        status_color = "green" if task_detail['status'] == 'completed' else "red" if task_detail['status'] == 'failed' else "yellow"
        table.add_row(
            task_detail['title'],
            f"[{status_color}]{task_detail['status']}[/]",
            task_detail.get('assigned_agent', 'N/A'),
            f"{task_detail.get('duration', 0):.2f}s" if task_detail.get('duration') else '-',
        )
    
    console.print(table)

    # Show metrics
    console.print()
    metrics = orchestrator.metrics.get_platform_stats()
    
    console.print(Panel.fit(
        f"[bold]📊 Platform Metrics[/]

"
        f"Total Executions: {metrics.get('total_executions', 0)}
"
        f"Success Rate: {metrics.get('success_rate', 0):.1%}
"
        f"Avg Duration: {metrics.get('avg_duration', 0):.2f}s
"
        f"Total Tokens: {metrics.get('total_tokens', 0)}",
        border_style="blue",
    ))

    # Event history
    console.print()
    events = orchestrator.event_bus.get_history(limit=10)
    
    table = Table(title="Recent Events", show_header=True, header_style="bold magenta")
    table.add_column("Type")
    table.add_column("Source")
    table.add_column("Data")
    
    for event in events:
        table.add_row(
            event.type,
            event.source[:8],
            str(event.data)[:60],
        )
    
    console.print(table)
    console.print()
    console.print("[bold cyan]Demo complete! Run `python main.py` to start the full platform.[/]")
    console.print()


if __name__ == "__main__":
    asyncio.run(run_demo())
