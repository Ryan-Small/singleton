"""Base memory store protocol definition."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable


@dataclass
class MessageScope:
    """Represents the scope context for a message."""

    user_id: int
    channel_id: int
    guild_id: int | None
    is_dm: bool


@runtime_checkable
class MemoryStore(Protocol):
    """Abstract interface for memory storage."""

    async def store(
        self,
        scope: MessageScope,
        content: str,
        role: str,
    ) -> None:
        """Store a message in memory.

        Args:
            scope: The message scope (user, channel, guild, is_dm).
            content: The message content.
            role: The message role ('user' or 'assistant').
        """
        ...

    async def retrieve(
        self,
        scope: MessageScope,
        query: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Retrieve relevant messages from memory.

        Args:
            scope: The scope to filter messages by.
            query: The query text for semantic search.
            limit: Maximum number of messages to retrieve.

        Returns:
            A list of message records.
        """
        ...
