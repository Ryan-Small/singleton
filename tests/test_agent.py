"""Tests for core agent module."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock

import pytest

from singleton.core import CoreAgent
from singleton.core.types import AgentResponse, ConversationScope
from singleton.interface.base import InterfaceConstraints


class MockLLMClient:
    """Mock LLM client for testing."""

    def __init__(self, response: str = "Test response") -> None:
        self.response = response
        self.generate = AsyncMock(return_value=response)


class MockMemoryStore:
    """Mock memory store for testing."""

    def __init__(self) -> None:
        self.store = AsyncMock()
        self.retrieve = AsyncMock(return_value=[])


@pytest.fixture
def mock_llm_client() -> MockLLMClient:
    """Create a mock LLM client."""
    return MockLLMClient()


@pytest.fixture
def mock_memory_store() -> MockMemoryStore:
    """Create a mock memory store."""
    return MockMemoryStore()


@pytest.fixture
def constraints() -> InterfaceConstraints:
    """Create test interface constraints."""
    return InterfaceConstraints(
        name="Test",
        max_message_length=2000,
        supports_markdown=True,
        supports_code_blocks=True,
    )


@pytest.fixture
def scope() -> ConversationScope:
    """Create a test conversation scope."""
    return ConversationScope(
        user_id="123",
        conversation_id="456",
        context_id=None,
    )


class TestCoreAgent:
    """Tests for CoreAgent."""

    def test_creates_with_llm_client(self, mock_llm_client: MockLLMClient) -> None:
        """CoreAgent can be created with just an LLM client."""
        agent = CoreAgent(llm_client=mock_llm_client)
        assert agent.llm_client is mock_llm_client
        assert agent.memory_store is None

    def test_creates_with_memory_store(
        self, mock_llm_client: MockLLMClient, mock_memory_store: MockMemoryStore
    ) -> None:
        """CoreAgent can be created with a memory store."""
        agent = CoreAgent(
            llm_client=mock_llm_client,
            memory_store=mock_memory_store,
        )
        assert agent.memory_store is mock_memory_store


class TestCoreAgentProcessMessage:
    """Tests for CoreAgent.process_message."""

    async def test_returns_agent_response(
        self,
        mock_llm_client: MockLLMClient,
        constraints: InterfaceConstraints,
        scope: ConversationScope,
    ) -> None:
        """process_message returns an AgentResponse."""
        agent = CoreAgent(llm_client=mock_llm_client)

        response = await agent.process_message(
            content="Hello",
            scope=scope,
            constraints=constraints,
        )

        assert isinstance(response, AgentResponse)
        assert response.content == "Test response"
        assert response.should_respond is True

    async def test_calls_llm_with_prompt(
        self,
        mock_llm_client: MockLLMClient,
        constraints: InterfaceConstraints,
        scope: ConversationScope,
    ) -> None:
        """process_message calls LLM with the message content."""
        agent = CoreAgent(llm_client=mock_llm_client)

        await agent.process_message(
            content="Hello agent",
            scope=scope,
            constraints=constraints,
        )

        mock_llm_client.generate.assert_called_once()
        call_args = mock_llm_client.generate.call_args
        assert "Hello agent" in call_args[0][0]

    async def test_passes_system_prompt_from_constraints(
        self,
        mock_llm_client: MockLLMClient,
        constraints: InterfaceConstraints,
        scope: ConversationScope,
    ) -> None:
        """process_message passes system prompt from interface constraints."""
        agent = CoreAgent(llm_client=mock_llm_client)

        await agent.process_message(
            content="Hello",
            scope=scope,
            constraints=constraints,
        )

        call_kwargs = mock_llm_client.generate.call_args[1]
        assert "system" in call_kwargs
        assert "Test" in call_kwargs["system"]  # Interface name in prompt

    async def test_returns_empty_when_should_respond_false(
        self,
        mock_llm_client: MockLLMClient,
        constraints: InterfaceConstraints,
        scope: ConversationScope,
    ) -> None:
        """process_message returns empty response when should_respond is False."""
        agent = CoreAgent(llm_client=mock_llm_client)

        response = await agent.process_message(
            content="Hello",
            scope=scope,
            constraints=constraints,
            should_respond=False,
        )

        assert response.content == ""
        assert response.should_respond is False
        mock_llm_client.generate.assert_not_called()

    async def test_stores_user_message_in_memory(
        self,
        mock_llm_client: MockLLMClient,
        mock_memory_store: MockMemoryStore,
        constraints: InterfaceConstraints,
        scope: ConversationScope,
    ) -> None:
        """process_message stores user message in memory."""
        agent = CoreAgent(
            llm_client=mock_llm_client,
            memory_store=mock_memory_store,
        )

        await agent.process_message(
            content="Hello",
            scope=scope,
            constraints=constraints,
        )

        # Should store both user message and assistant response
        assert mock_memory_store.store.call_count == 2

    async def test_retrieves_context_from_memory(
        self,
        mock_llm_client: MockLLMClient,
        mock_memory_store: MockMemoryStore,
        constraints: InterfaceConstraints,
        scope: ConversationScope,
    ) -> None:
        """process_message retrieves context from memory."""
        mock_memory_store.retrieve = AsyncMock(
            return_value=[
                {"role": "user", "content": "Previous message"},
                {"role": "assistant", "content": "Previous response"},
            ]
        )
        agent = CoreAgent(
            llm_client=mock_llm_client,
            memory_store=mock_memory_store,
        )

        await agent.process_message(
            content="Hello",
            scope=scope,
            constraints=constraints,
        )

        mock_memory_store.retrieve.assert_called_once()


class TestContextFormatter:
    """Tests for ContextFormatter."""

    def test_formats_empty_context(self) -> None:
        """ContextFormatter returns just the message when no context."""
        from singleton.core.context import ContextFormatter

        formatter = ContextFormatter()
        result = formatter.format([], "Hello")

        assert result == "Hello"

    def test_formats_with_context(self) -> None:
        """ContextFormatter includes previous messages in output."""
        from singleton.core.context import ContextFormatter

        formatter = ContextFormatter()
        messages: list[dict[str, Any]] = [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello!"},
        ]
        result = formatter.format(messages, "How are you?")

        assert "Previous conversation:" in result
        assert "Hi" in result
        assert "Hello!" in result
        assert "How are you?" in result


class TestInterfaceConstraints:
    """Tests for InterfaceConstraints."""

    def test_builds_system_prompt_with_name(self) -> None:
        """build_system_prompt includes interface name."""
        constraints = InterfaceConstraints(
            name="Discord",
            max_message_length=2000,
            supports_markdown=True,
            supports_code_blocks=True,
        )

        prompt = constraints.build_system_prompt()

        assert "Discord" in prompt

    def test_builds_system_prompt_with_char_limit(self) -> None:
        """build_system_prompt includes character limit."""
        constraints = InterfaceConstraints(
            name="Discord",
            max_message_length=2000,
            supports_markdown=True,
            supports_code_blocks=True,
        )

        prompt = constraints.build_system_prompt()

        assert "1800" in prompt  # 90% of 2000

    def test_builds_system_prompt_with_markdown_support(self) -> None:
        """build_system_prompt mentions markdown when supported."""
        constraints = InterfaceConstraints(
            name="Test",
            max_message_length=1000,
            supports_markdown=True,
            supports_code_blocks=False,
        )

        prompt = constraints.build_system_prompt()

        assert "markdown" in prompt.lower()
