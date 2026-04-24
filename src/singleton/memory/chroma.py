"""ChromaDB memory store implementation."""

from __future__ import annotations

import asyncio
import time
from functools import partial
from typing import TYPE_CHECKING, Any
from uuid import UUID

import structlog

if TYPE_CHECKING:
    from chromadb.api.models.Collection import Collection

from singleton.memory.base import MessageScope

logger = structlog.get_logger()


class ChromaStore:
    """Memory store using ChromaDB for semantic search."""

    def __init__(self, collection: Collection) -> None:
        """Initialize ChromaStore.

        Args:
            collection: A ChromaDB collection.
        """
        self.collection = collection

    async def store(
        self,
        message_id: UUID,
        scope: MessageScope,
        content: str,
        embedding: list[float],
    ) -> None:
        """Store a message embedding in ChromaDB.

        Args:
            message_id: The message UUID.
            scope: The message scope.
            content: The message content (stored as document).
            embedding: The embedding vector.
        """
        start = time.monotonic()
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            partial(
                self.collection.add,
                ids=[str(message_id)],
                embeddings=[embedding],
                documents=[content],
                metadatas=[
                    {
                        "user_id": scope.user_id,
                        "channel_id": scope.channel_id,
                        "guild_id": scope.guild_id if scope.guild_id else 0,
                        "is_dm": scope.is_dm,
                    }
                ],
            ),
        )
        duration_ms = (time.monotonic() - start) * 1000
        logger.debug(
            "chroma_store",
            message_id=str(message_id),
            duration_ms=round(duration_ms, 2),
        )

    async def search(
        self,
        scope: MessageScope,
        embedding: list[float],
        limit: int = 10,
    ) -> list[UUID]:
        """Search for semantically similar messages.

        Args:
            scope: The scope to filter by.
            embedding: The query embedding vector.
            limit: Maximum number of results.

        Returns:
            A list of message UUIDs sorted by similarity.
        """
        start = time.monotonic()
        if scope.is_dm:
            where_filter: dict[str, Any] = {
                "$and": [
                    {"user_id": {"$eq": scope.user_id}},
                    {"is_dm": {"$eq": True}},
                ]
            }
        else:
            where_filter = {
                "$and": [
                    {"channel_id": {"$eq": scope.channel_id}},
                    {"is_dm": {"$eq": False}},
                ]
            }

        loop = asyncio.get_event_loop()
        results = await loop.run_in_executor(
            None,
            partial(
                self.collection.query,
                query_embeddings=[embedding],
                n_results=limit,
                where=where_filter,
            ),
        )

        ids = results.get("ids", [[]])[0]
        result_ids = [UUID(id_str) for id_str in ids]
        duration_ms = (time.monotonic() - start) * 1000
        logger.debug(
            "chroma_search",
            results=len(result_ids),
            is_dm=scope.is_dm,
            duration_ms=round(duration_ms, 2),
        )
        return result_ids
