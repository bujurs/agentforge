"""Base tool class with validation and error handling."""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolResult:
    """Standardized tool execution result."""
    success: bool
    output: Any
    error: str | None = None
    duration: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseTool(ABC):
    """
    Abstract base class for all tools.
    
    Tools must implement:
    - name: Tool identifier
    - description: Human-readable description
    - execute(): Core execution logic
    
    Features:
    - Input validation
    - Execution timing
    - Error wrapping
    - Usage tracking
    """

    name: str = "base_tool"
    description: str = "Base tool"
    parameters: dict[str, Any] = {}

    def __init__(self):
        self._execution_count = 0
        self._total_duration = 0.0

    async def __call__(self, **kwargs) -> ToolResult:
        """Execute tool with validation and timing."""
        start = time.time()
        self._execution_count += 1

        try:
            # Validate inputs
            validated = self.validate(kwargs)
            
            # Execute
            if hasattr(self.execute, '__call__'):
                result = await self.execute(**validated)
            else:
                result = self.execute(**validated)
            
            duration = time.time() - start
            self._total_duration += duration

            return ToolResult(
                success=True,
                output=result,
                duration=duration,
                metadata={"tool": self.name, "execution_count": self._execution_count},
            )
        except Exception as e:
            duration = time.time() - start
            self._total_duration += duration
            return ToolResult(
                success=False,
                output=None,
                error=str(e),
                duration=duration,
                metadata={"tool": self.name},
            )

    def validate(self, inputs: dict[str, Any]) -> dict[str, Any]:
        """Validate and sanitize inputs. Override for custom validation."""
        return inputs

    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """Execute the tool. Must be implemented by subclasses."""
        pass

    def get_stats(self) -> dict[str, Any]:
        """Get tool usage statistics."""
        return {
            "name": self.name,
            "executions": self._execution_count,
            "total_duration": round(self._total_duration, 3),
            "avg_duration": round(self._total_duration / self._execution_count, 3) if self._execution_count else 0,
        }
