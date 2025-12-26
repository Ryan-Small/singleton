"""Tests for agent module."""

from unittest.mock import AsyncMock, MagicMock

import pytest

from singleton.agent import create_agent
from singleton.config import Settings
from singleton.llm.base import LLMClient


class MockLLMClient:
    """Mock LLM client for testing."""

    def __init__(self, response: str = "Test response") -> None:
        self.response = response
        self.generate = AsyncMock(return_value=response)


class TestCreateAgent:
    """Tests for create_agent function."""

    @pytest.fixture
    def mock_llm_client(self) -> MockLLMClient:
        """Create a mock LLM client."""
        return MockLLMClient()

    def test_create_agent_returns_agent(
        self, settings: Settings, mock_llm_client: LLMClient
    ) -> None:
        """create_agent returns a configured Bot instance."""
        agent = create_agent(settings, mock_llm_client)
        assert agent is not None
        assert agent.command_prefix == settings.command_prefix

    def test_create_agent_has_intents(
        self, settings: Settings, mock_llm_client: LLMClient
    ) -> None:
        """Agent has required intents configured."""
        agent = create_agent(settings, mock_llm_client)
        assert agent.intents.members is True
        assert agent.intents.message_content is True


class TestAgentOnMessage:
    """Tests for on_message event handler with LLM integration."""

    @pytest.fixture
    def mock_llm_client(self) -> MockLLMClient:
        """Create a mock LLM client."""
        return MockLLMClient(response="Hello from the LLM!")

    @pytest.fixture
    def agent(self, settings: Settings, mock_llm_client: LLMClient) -> MagicMock:
        """Create an agent for testing."""
        return create_agent(settings, mock_llm_client)

    async def test_on_message_calls_llm_for_dm(
        self, settings: Settings, mock_llm_client: MockLLMClient
    ) -> None:
        """on_message calls LLM client for direct messages."""
        import discord

        agent = create_agent(settings, mock_llm_client)

        # Create mock message
        mock_message = MagicMock(spec=discord.Message)
        mock_message.author = MagicMock()
        mock_message.content = "Hello agent"
        mock_message.channel = MagicMock(spec=discord.DMChannel)
        mock_message.channel.send = AsyncMock()
        mock_message.channel.typing = MagicMock(return_value=AsyncMock())

        # Ensure the message is not from the agent
        agent._connection.user = MagicMock()
        mock_message.author.__eq__ = lambda self, other: False

        # Dispatch the on_message event
        await agent.on_message(mock_message)

        # Verify LLM was called
        mock_llm_client.generate.assert_called_once_with("Hello agent")

    async def test_on_message_sends_llm_response(
        self, settings: Settings, mock_llm_client: MockLLMClient
    ) -> None:
        """on_message sends the LLM response to the channel."""
        import discord

        agent = create_agent(settings, mock_llm_client)

        mock_message = MagicMock(spec=discord.Message)
        mock_message.author = MagicMock()
        mock_message.content = "Tell me a joke"
        mock_message.channel = MagicMock(spec=discord.DMChannel)
        mock_message.channel.send = AsyncMock()
        mock_message.channel.typing = MagicMock(return_value=AsyncMock())

        agent._connection.user = MagicMock()
        mock_message.author.__eq__ = lambda self, other: False

        await agent.on_message(mock_message)

        mock_message.channel.send.assert_called_once_with("Hello from the LLM!")

    async def test_on_message_ignores_own_messages(
        self, settings: Settings, mock_llm_client: MockLLMClient
    ) -> None:
        """on_message ignores messages from the agent itself."""
        import discord

        agent = create_agent(settings, mock_llm_client)
        agent._connection.user = MagicMock()

        mock_message = MagicMock(spec=discord.Message)
        mock_message.author = agent.user
        mock_message.content = "Self message"
        mock_message.channel = MagicMock(spec=discord.DMChannel)

        await agent.on_message(mock_message)

        mock_llm_client.generate.assert_not_called()

    async def test_on_message_ignores_commands(
        self, settings: Settings, mock_llm_client: MockLLMClient
    ) -> None:
        """on_message ignores command messages."""
        import discord

        agent = create_agent(settings, mock_llm_client)
        agent._connection.user = MagicMock()

        mock_message = MagicMock(spec=discord.Message)
        mock_message.author = MagicMock()
        mock_message.content = "!ping"
        mock_message.channel = MagicMock(spec=discord.TextChannel)
        mock_message.author.__eq__ = lambda self, other: False

        await agent.on_message(mock_message)

        mock_llm_client.generate.assert_not_called()

    async def test_on_message_handles_llm_error(
        self, settings: Settings
    ) -> None:
        """on_message sends error message when LLM fails."""
        import discord

        error_client = MockLLMClient()
        error_client.generate = AsyncMock(
            side_effect=ConnectionError("LLM unavailable")
        )
        agent = create_agent(settings, error_client)

        mock_message = MagicMock(spec=discord.Message)
        mock_message.author = MagicMock()
        mock_message.content = "Hello"
        mock_message.channel = MagicMock(spec=discord.DMChannel)
        mock_message.channel.send = AsyncMock()
        mock_message.channel.typing = MagicMock(return_value=AsyncMock())

        agent._connection.user = MagicMock()
        mock_message.author.__eq__ = lambda self, other: False

        await agent.on_message(mock_message)

        mock_message.channel.send.assert_called_once_with(
            "Sorry, I'm having trouble processing your request right now."
        )


class TestAgentCommands:
    """Tests for agent commands."""

    @pytest.fixture
    def mock_llm_client(self) -> MockLLMClient:
        """Create a mock LLM client."""
        return MockLLMClient()

    async def test_ping_command_responds(
        self, settings: Settings, mock_llm_client: LLMClient
    ) -> None:
        """ping command sends response."""
        from discord.ext import commands

        agent = create_agent(settings, mock_llm_client)

        # Create mock context
        mock_ctx = MagicMock(spec=commands.Context)
        mock_ctx.author = MagicMock()
        mock_ctx.author.__str__ = lambda self: "TestUser#1234"
        mock_ctx.guild = MagicMock()
        mock_ctx.guild.__str__ = lambda self: "TestGuild"
        mock_ctx.send = AsyncMock()

        # Get the ping command and invoke it
        ping_cmd = agent.get_command("ping")
        assert ping_cmd is not None

        await ping_cmd.callback(mock_ctx)

        mock_ctx.send.assert_called_once_with("Pong! I received your command.")
