"""Tests for memory module."""

from __future__ import annotations

from dataclasses import dataclass
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import UUID

import pytest

from singleton.config import Settings


@dataclass
class MessageScope:
    """Represents the scope context for a message."""

    user_id: int
    channel_id: int
    guild_id: int | None
    is_dm: bool


class TestMemoryStoreProtocol:
    """Tests for MemoryStore protocol compliance."""

    async def test_composite_store_implements_protocol(self) -> None:
        """CompositeMemoryStore conforms to MemoryStore protocol."""
        from singleton.memory.base import MemoryStore
        from singleton.memory.store import CompositeMemoryStore

        mock_postgres = MagicMock()
        mock_chroma = MagicMock()
        mock_embedding = MagicMock()

        store = CompositeMemoryStore(
            postgres=mock_postgres,
            chroma=mock_chroma,
            embedding_client=mock_embedding,
        )
        assert isinstance(store, MemoryStore)


class TestPostgresStore:
    """Tests for PostgresStore implementation."""

    @pytest.fixture
    def mock_pool(self) -> MagicMock:
        """Create a mock connection pool."""
        pool = MagicMock()
        pool.acquire = MagicMock(return_value=AsyncMock())
        return pool

    async def test_store_message_inserts_record(self, mock_pool: MagicMock) -> None:
        """store() inserts a message record into the database."""
        from singleton.memory.postgres import PostgresStore

        mock_conn = AsyncMock()
        mock_conn.fetchrow = AsyncMock(
            return_value={"id": "123e4567-e89b-12d3-a456-426614174000"}
        )
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn

        store = PostgresStore(pool=mock_pool)
        scope = MessageScope(
            user_id=123, channel_id=456, guild_id=789, is_dm=False
        )

        result = await store.store(
            scope=scope,
            content="Hello world",
            role="user",
        )

        assert result == UUID("123e4567-e89b-12d3-a456-426614174000")
        mock_conn.fetchrow.assert_called_once()

    async def test_retrieve_returns_messages(self, mock_pool: MagicMock) -> None:
        """retrieve() returns messages matching scope."""
        from singleton.memory.postgres import PostgresStore

        mock_conn = AsyncMock()
        mock_conn.fetch = AsyncMock(
            return_value=[
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "content": "Hello",
                    "role": "user",
                },
                {
                    "id": "123e4567-e89b-12d3-a456-426614174001",
                    "content": "Hi there",
                    "role": "assistant",
                },
            ]
        )
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn

        store = PostgresStore(pool=mock_pool)
        scope = MessageScope(
            user_id=123, channel_id=456, guild_id=789, is_dm=False
        )

        messages = await store.retrieve(scope=scope, limit=10)

        assert len(messages) == 2
        assert messages[0]["content"] == "Hello"
        assert messages[1]["role"] == "assistant"

    async def test_retrieve_by_ids_returns_matching(
        self, mock_pool: MagicMock
    ) -> None:
        """retrieve_by_ids() returns messages with matching IDs."""
        from singleton.memory.postgres import PostgresStore

        mock_conn = AsyncMock()
        mock_conn.fetch = AsyncMock(
            return_value=[
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "content": "Test message",
                    "role": "user",
                }
            ]
        )
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn

        store = PostgresStore(pool=mock_pool)
        ids = [UUID("123e4567-e89b-12d3-a456-426614174000")]

        messages = await store.retrieve_by_ids(ids=ids)

        assert len(messages) == 1
        assert messages[0]["content"] == "Test message"


class TestChromaStore:
    """Tests for ChromaStore implementation."""

    @pytest.fixture
    def mock_collection(self) -> MagicMock:
        """Create a mock Chroma collection."""
        return MagicMock()

    async def test_store_adds_embedding(self, mock_collection: MagicMock) -> None:
        """store() adds embedding to ChromaDB."""
        from singleton.memory.chroma import ChromaStore

        store = ChromaStore(collection=mock_collection)
        scope = MessageScope(
            user_id=123, channel_id=456, guild_id=789, is_dm=False
        )

        await store.store(
            message_id=UUID("123e4567-e89b-12d3-a456-426614174000"),
            scope=scope,
            content="Hello world",
            embedding=[0.1, 0.2, 0.3],
        )

        mock_collection.add.assert_called_once()
        call_kwargs = mock_collection.add.call_args[1]
        assert call_kwargs["ids"] == ["123e4567-e89b-12d3-a456-426614174000"]
        assert call_kwargs["embeddings"] == [[0.1, 0.2, 0.3]]

    async def test_search_returns_matching_ids(
        self, mock_collection: MagicMock
    ) -> None:
        """search() returns IDs of semantically similar messages."""
        from singleton.memory.chroma import ChromaStore

        uuid1 = "123e4567-e89b-12d3-a456-426614174000"
        uuid2 = "123e4567-e89b-12d3-a456-426614174001"
        mock_collection.query.return_value = {
            "ids": [[uuid1, uuid2]],
            "distances": [[0.1, 0.2]],
        }

        store = ChromaStore(collection=mock_collection)
        scope = MessageScope(
            user_id=123, channel_id=456, guild_id=789, is_dm=False
        )

        results = await store.search(
            scope=scope,
            embedding=[0.1, 0.2, 0.3],
            limit=5,
        )

        assert results == [UUID(uuid1), UUID(uuid2)]
        mock_collection.query.assert_called_once()


class TestCompositeMemoryStore:
    """Tests for CompositeMemoryStore implementation."""

    @pytest.fixture
    def mock_postgres(self) -> MagicMock:
        """Create a mock PostgresStore."""
        return MagicMock()

    @pytest.fixture
    def mock_chroma(self) -> MagicMock:
        """Create a mock ChromaStore."""
        return MagicMock()

    @pytest.fixture
    def mock_embedding_client(self) -> MagicMock:
        """Create a mock embedding client."""
        client = MagicMock()
        client.embed.return_value = [0.1, 0.2, 0.3]
        return client

    async def test_store_saves_to_both_stores(
        self,
        mock_postgres: MagicMock,
        mock_chroma: MagicMock,
        mock_embedding_client: MagicMock,
    ) -> None:
        """store() saves message to PostgreSQL and ChromaDB."""
        from singleton.memory.store import CompositeMemoryStore

        mock_postgres.store = AsyncMock(
            return_value=UUID("123e4567-e89b-12d3-a456-426614174000")
        )
        mock_chroma.store = AsyncMock()

        store = CompositeMemoryStore(
            postgres=mock_postgres,
            chroma=mock_chroma,
            embedding_client=mock_embedding_client,
        )
        scope = MessageScope(
            user_id=123, channel_id=456, guild_id=789, is_dm=False
        )

        await store.store(scope=scope, content="Hello", role="user")

        mock_postgres.store.assert_called_once()
        mock_chroma.store.assert_called_once()
        mock_embedding_client.embed.assert_called_once_with("Hello")

    async def test_retrieve_uses_semantic_search(
        self,
        mock_postgres: MagicMock,
        mock_chroma: MagicMock,
        mock_embedding_client: MagicMock,
    ) -> None:
        """retrieve() uses ChromaDB for semantic search, fetches from PostgreSQL."""
        from singleton.memory.store import CompositeMemoryStore

        mock_chroma.search = AsyncMock(
            return_value=[UUID("123e4567-e89b-12d3-a456-426614174000")]
        )
        mock_postgres.retrieve_by_ids = AsyncMock(
            return_value=[
                {"id": "123e4567-e89b-12d3-a456-426614174000", "content": "Hello"}
            ]
        )

        store = CompositeMemoryStore(
            postgres=mock_postgres,
            chroma=mock_chroma,
            embedding_client=mock_embedding_client,
        )
        scope = MessageScope(
            user_id=123, channel_id=456, guild_id=789, is_dm=False
        )

        messages = await store.retrieve(
            scope=scope, query="greeting", limit=10
        )

        assert len(messages) == 1
        mock_embedding_client.embed.assert_called_with("greeting")
        mock_chroma.search.assert_called_once()
        mock_postgres.retrieve_by_ids.assert_called_once()


class TestGetMemoryStore:
    """Tests for get_memory_store factory function."""

    async def test_returns_none_when_disabled(self) -> None:
        """get_memory_store returns None when memory is disabled."""
        from singleton.memory import get_memory_store

        settings = Settings(
            discord_token="test-token",
            memory_enabled=False,
        )

        mock_embedding = MagicMock()
        store = await get_memory_store(settings, embedding_client=mock_embedding)

        assert store is None

    async def test_returns_composite_store_when_enabled(self) -> None:
        """get_memory_store returns CompositeMemoryStore when enabled."""
        with (
            patch("singleton.memory.asyncpg.create_pool") as mock_create_pool,
            patch("singleton.memory.chromadb.HttpClient") as mock_chroma_client,
        ):
            mock_pool = MagicMock()
            mock_create_pool.return_value = AsyncMock(return_value=mock_pool)()

            mock_chroma = MagicMock()
            mock_chroma.get_or_create_collection.return_value = MagicMock()
            mock_chroma_client.return_value = mock_chroma

            from singleton.memory import get_memory_store
            from singleton.memory.store import CompositeMemoryStore

            settings = Settings(
                discord_token="test-token",
                memory_enabled=True,
                postgres_url="postgresql://test:test@localhost/test",
                chroma_host="http://localhost:8000",
            )

            mock_embedding = MagicMock()
            store = await get_memory_store(settings, embedding_client=mock_embedding)

            assert isinstance(store, CompositeMemoryStore)
