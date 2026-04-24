"""Memory store module."""

from __future__ import annotations

from typing import TYPE_CHECKING

import asyncpg
import chromadb

if TYPE_CHECKING:
    from singleton.embedding.base import EmbeddingClient

from singleton.config import Settings
from singleton.memory.base import MemoryStore, MessageScope
from singleton.memory.chroma import ChromaStore
from singleton.memory.postgres import PostgresStore
from singleton.memory.store import CompositeMemoryStore

__all__ = ["MemoryStore", "MessageScope", "get_memory_store"]


async def get_memory_store(
    settings: Settings,
    embedding_client: EmbeddingClient,
) -> CompositeMemoryStore | None:
    """Factory to create memory store based on configuration.

    Args:
        settings: Application settings with memory configuration.
        embedding_client: Client for generating embeddings.

    Returns:
        A CompositeMemoryStore instance, or None if memory is disabled.
    """
    if not settings.memory_enabled:
        return None

    # Create PostgreSQL connection pool
    pool = await asyncpg.create_pool(settings.postgres_url)
    postgres_store = PostgresStore(pool=pool)

    # Create ChromaDB client and collection
    chroma_client = chromadb.HttpClient(host=settings.chroma_host)
    collection = chroma_client.get_or_create_collection(name="messages")
    chroma_store = ChromaStore(collection=collection)

    return CompositeMemoryStore(
        postgres=postgres_store,
        chroma=chroma_store,
        embedding_client=embedding_client,
    )
