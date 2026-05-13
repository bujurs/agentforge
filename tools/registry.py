"""Tool registry with discovery and management."""

from __future__ import annotations

from typing import Any

from .base import BaseTool


class ToolRegistry:
    """
    Central registry for tool discovery and management.
    
    Features:
    - Register/unregister tools
    - Search by name or capability
    - Tool composition
    - Usage tracking
    """

    def __init__(self):
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        """Register a tool."""
        self._tools[tool.name] = tool

    def unregister(self, name: str) -> None:
        """Remove a tool from registry."""
        self._tools.pop(name, None)

    def get(self, name: str) -> BaseTool | None:
        """Get a tool by name."""
        return self._tools.get(name)

    def list_tools(self) -> list[dict[str, Any]]:
        """List all registered tools."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "stats": tool.get_stats(),
            }
            for tool in self._tools.values()
        ]

    def search(self, query: str) -> list[BaseTool]:
        """Search tools by name or description."""
        query_lower = query.lower()
        return [
            tool for tool in self._tools.values()
            if query_lower in tool.name.lower() or query_lower in tool.description.lower()
        ]

    def get_tools_dict(self) -> dict[str, Any]:
        """Get tools as callable dictionary."""
        return {name: tool for name, tool in self._tools.items()}

    def get_stats(self) -> dict[str, Any]:
        """Get registry statistics."""
        return {
            "total_tools": len(self._tools),
            "tools": {name: tool.get_stats() for name, tool in self._tools.items()},
        }
