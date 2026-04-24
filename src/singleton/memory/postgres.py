"""PostgreSQL memory store implementation."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, Any
from uuid import UUID

import structlog

if TYPE_CHECKING:
    import asyncpg

from singleton.memory.base import MessageScope

logger = structlog.get_logger()


class PostgresStore:
    """Memory store using PostgreSQL for structured message storage."""

    def __init__(self, pool: asyncpg.Pool[asyncpg.Record]) -> None:
        """Initialize PostgresStore.

        Args:
            pool: An asyncpg connection pool.
        """
        self.pool = pool

    async def store(
        self,
        scope: MessageScope,
        content: str,
        role: str,
    ) -> UUID:
        """Store a message in PostgreSQL.

        Args:
            scope: The message scope.
            content: The message content.
            role: The message role ('user' or 'assistant').

        Returns:
            The UUID of the stored message.
        """
        start = time.monotonic()
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO messages
                    (user_id, channel_id, guild_id, is_dm, role, content)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
                """,
                scope.user_id,
                scope.channel_id,
                scope.guild_id,
                scope.is_dm,
                role,
                content,
            )
            message_id = UUID(str(row["id"]))
            duration_ms = (time.monotonic() - start) * 1000
            logger.debug(
                "postgres_store",
                message_id=str(message_id),
                role=role,
                duration_ms=round(duration_ms, 2),
            )
            return message_id

    async def retrieve(
        self,
        scope: MessageScope,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Retrieve recent messages for a scope.

        Args:
            scope: The scope to filter messages by.
            limit: Maximum number of messages to retrieve.

        Returns:
            A list of message records.
        """
        start = time.monotonic()
        async with self.pool.acquire() as conn:
            if scope.is_dm:
                rows = await conn.fetch(
                    """
                    SELECT id, content, role, created_at
                    FROM messages
                    WHERE user_id = $1 AND is_dm = true
                    ORDER BY created_at DESC
                    LIMIT $2
                    """,
                    scope.user_id,
                    limit,
                )
            else:
                rows = await conn.fetch(
                    """
                    SELECT id, content, role, created_at
                    FROM messages
                    WHERE channel_id = $1 AND is_dm = false
                    ORDER BY created_at DESC
                    LIMIT $2
                    """,
                    scope.channel_id,
                    limit,
                )
            results = [dict(row) for row in rows]
            duration_ms = (time.monotonic() - start) * 1000
            logger.debug(
                "postgres_retrieve",
                count=len(results),
                is_dm=scope.is_dm,
                duration_ms=round(duration_ms, 2),
            )
            return results

    async def retrieve_by_ids(
        self,
        ids: list[UUID],
    ) -> list[dict[str, Any]]:
        """Retrieve messages by their IDs.

        Args:
            ids: List of message UUIDs to retrieve.

        Returns:
            A list of message records.
        """
        start = time.monotonic()
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, content, role, created_at
                FROM messages
                WHERE id = ANY($1)
                ORDER BY created_at DESC
                """,
                ids,
            )
            results = [dict(row) for row in rows]
            duration_ms = (time.monotonic() - start) * 1000
            logger.debug(
                "postgres_retrieve_by_ids",
                requested=len(ids),
                found=len(results),
                duration_ms=round(duration_ms, 2),
            )
            return results
