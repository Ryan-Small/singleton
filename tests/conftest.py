"""Pytest fixtures for singleton bot tests."""

import pytest

from singleton.config import Settings


@pytest.fixture
def settings() -> Settings:
    """Create test settings with mock values."""
    return Settings(
        discord_token="test-token-12345",
        command_prefix="!",
        log_level="DEBUG",
    )
