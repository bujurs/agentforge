"""File operations tool for reading and writing files."""

from __future__ import annotations

import os
from typing import Any

from .base import BaseTool


class FileOperationsTool(BaseTool):
    """
    File operations tool for agent file access.
    
    Supports:
    - Read file contents
    - Write files
    - List directory contents
    - File metadata
    """

    name = "file_operations"
    description = "Read, write, and manage files"
    parameters = {
        "operation": {"type": "string", "enum": ["read", "write", "list", "exists"]},
        "path": {"type": "string", "description": "File or directory path"},
        "content": {"type": "string", "description": "Content to write (for write operation)"},
    }

    def __init__(self, base_dir: str = "/tmp/agentforge"):
        super().__init__()
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)

    def validate(self, inputs: dict[str, Any]) -> dict[str, Any]:
        """Validate file operations."""
        path = inputs.get("path", "")
        # Prevent directory traversal
        if ".." in path:
            raise ValueError("Directory traversal not allowed")
        return inputs

    def execute(self, operation: str, path: str, content: str = "", **kwargs) -> dict[str, Any]:
        """Execute file operation."""
        full_path = os.path.join(self.base_dir, path)
        
        if operation == "read":
            if not os.path.exists(full_path):
                return {"error": "File not found", "path": path}
            with open(full_path, "r") as f:
                return {"content": f.read(), "path": path, "size": os.path.getsize(full_path)}
        
        elif operation == "write":
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w") as f:
                f.write(content)
            return {"success": True, "path": path, "bytes_written": len(content)}
        
        elif operation == "list":
            if os.path.isdir(full_path):
                items = os.listdir(full_path)
                return {"items": items, "count": len(items), "path": path}
            return {"error": "Not a directory", "path": path}
        
        elif operation == "exists":
            return {"exists": os.path.exists(full_path), "path": path}
        
        return {"error": f"Unknown operation: {operation}"}
