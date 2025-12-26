"""Tests for agent module."""

from singleton.agent import create_agent
from singleton.config import Settings


class TestCreateAgent:
    """Tests for create_agent function."""

    def test_create_agent_returns_agent(self, settings: Settings) -> None:
        """create_agent returns a configured Bot instance."""
        agent = create_agent(settings)
        assert agent is not None
        assert agent.command_prefix == settings.command_prefix

    def test_create_agent_has_intents(self, settings: Settings) -> None:
        """Agent has required intents configured."""
        agent = create_agent(settings)
        assert agent.intents.members is True
        assert agent.intents.message_content is True
