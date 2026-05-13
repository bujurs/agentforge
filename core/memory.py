"""Agent memory management with short-term and long-term storage."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any


@dataclass
class MemoryEntry:
    """Single memory entry."""
    role: str
    content: str
    timestamp: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)
    importance: float = 0.5  # 0-1 scale


class AgentMemory:
    """
    Agent memory system with:
    - Short-term buffer (conversation history)
    - Long-term storage (important facts)
    - Context window management
    - Summarization support
    """

    def __init__(self, agent_id: str, max_entries: int = 100):
        self.agent_id = agent_id
        self.max_entries = max_entries
        self.entries: deque[MemoryEntry] = deque(maxlen=max_entries)
        self.long_term: list[MemoryEntry] = []
        self._token_estimate = 0

    def add(self, role: str, content: str, importance: float = 0.5, metadata: dict[str, Any] | None = None) -> None:
        """Add entry to short-term memory."""
        entry = MemoryEntry(
            role=role,
            content=content,
            importance=importance,
            metadata=metadata or {},
        )
        self.entries.append(entry)
        self._token_estimate += len(content) // 4

        # Auto-promote important entries to long-term
        if importance > 0.8:
            self.long_term.append(entry)

    def get_messages(self) -> list[dict[str, str]]:
        """Get messages in LLM-compatible format."""
        return [{"role": e.role, "content": e.content} for e in self.entries]

    def get_context_window(self, max_tokens: int = 4000) -> list[dict[str, str]]:
        """Get messages fitting within token budget."""
        messages = []
        token_count = 0

        # Include long-term memory first
        for entry in self.long_term:
            tokens = len(entry.content) // 4
            if token_count + tokens <= max_tokens // 4:  # Reserve 75% for conversation
                messages.append({"role": entry.role, "content": entry.content})
                token_count += tokens

        # Add recent conversation
        for entry in reversed(self.entries):
            tokens = len(entry.content) // 4
            if token_count + tokens <= max_tokens:
                messages.insert(len(self.long_term), {"role": entry.role, "content": entry.content})
                token_count += tokens
            else:
                break

        return messages

    def search(self, query: str) -> list[MemoryEntry]:
        """Simple keyword search across memories."""
        query_lower = query.lower()
        results = []
        for entry in self.entries:
            if query_lower in entry.content.lower():
                results.append(entry)
        return results

    def summarize(self) -> str:
        """Generate a summary of memory contents."""
        if not self.entries:
            return "No memories stored."

        topics = set()
        for entry in self.entries:
            words = entry.content.split()[:5]
            topics.add(" ".join(words))

        return f"Memory contains {len(self.entries)} entries. Topics: {', '.join(list(topics)[:5])}"

    def clear(self) -> None:
        """Clear all memory."""
        self.entries.clear()
        self.long_term.clear()
        self._token_estimate = 0

    def get_stats(self) -> dict[str, Any]:
        """Get memory statistics."""
        return {
            "agent_id": self.agent_id,
            "short_term_entries": len(self.entries),
            "long_term_entries": len(self.long_term),
            "estimated_tokens": self._token_estimate,
            "max_entries": self.max_entries,
        }
