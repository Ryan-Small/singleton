"""Composite memory store combining PostgreSQL and ChromaDB."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from singleton.embedding.base import EmbeddingClient
    from singleton.memory.chroma import ChromaStore
    from singleton.memory.postgres import PostgresStore

from singleton.memory.base import MessageScope


class CompositeMemoryStore:
    """Memory store that combines PostgreSQL and ChromaDB.

    PostgreSQL stores the full message records (source of truth).
    ChromaDB stores embeddings for semantic search.
    """

    def __init__(
        self,
        postgres: PostgresStore,
        chroma: ChromaStore,
        embedding_client: EmbeddingClient,
    ) -> None:
        """Initialize CompositeMemoryStore.

        Args:
            postgres: PostgreSQL store for structured data.
            chroma: ChromaDB store for embeddings.
            embedding_client: Client for generating embeddings.
        """
        self.postgres = postgres
        self.chroma = chroma
        self.embedding_client = embedding_client

    async def _embed(self, text: str) -> list[float]:
        """Generate embedding in executor to avoid blocking."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None, self.embedding_client.embed, text
        )

    async def store(
        self,
        scope: MessageScope,
        content: str,
        role: str,
    ) -> None:
        """Store a message in both PostgreSQL and ChromaDB.

        Args:
            scope: The message scope.
            content: The message content.
            role: The message role ('user' or 'assistant').
        """
        # Generate embedding (in executor to avoid blocking)
        embedding = await self._embed(content)

        # Store in PostgreSQL first to get the ID
        message_id = await self.postgres.store(
            scope=scope,
            content=content,
            role=role,
        )

        # Store embedding in ChromaDB
        await self.chroma.store(
            message_id=message_id,
            scope=scope,
            content=content,
            embedding=embedding,
        )

    async def retrieve(
        self,
        scope: MessageScope,
        query: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        """Retrieve relevant messages using semantic search.

        Args:
            scope: The scope to filter messages by.
            query: The query text for semantic search.
            limit: Maximum number of messages to retrieve.

        Returns:
            A list of message records from PostgreSQL.
        """
        # Generate query embedding (in executor to avoid blocking)
        embedding = await self._embed(query)

        # Search ChromaDB for similar messages
        message_ids = await self.chroma.search(
            scope=scope,
            embedding=embedding,
            limit=limit,
        )

        if not message_ids:
            return []

        # Fetch full records from PostgreSQL
        return await self.postgres.retrieve_by_ids(ids=message_ids)
