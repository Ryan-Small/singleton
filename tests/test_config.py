"""Tests for configuration module."""

import pytest
from pydantic import ValidationError

from singleton.config import Settings


class TestSettings:
    """Tests for Settings class."""

    def test_settings_with_required_fields(self) -> None:
        """Settings loads with required discord_token."""
        settings = Settings(discord_token="test-token")
        assert settings.discord_token == "test-token"

    def test_settings_default_values(self) -> None:
        """Settings has correct defaults."""
        settings = Settings(discord_token="test-token", _env_file=None)  # type: ignore[call-arg]
        assert settings.command_prefix == "!"
        assert settings.log_level == "INFO"

    def test_settings_custom_values(self) -> None:
        """Settings accepts custom values."""
        settings = Settings(
            discord_token="test-token",
            command_prefix="?",
            log_level="DEBUG",
        )
        assert settings.command_prefix == "?"
        assert settings.log_level == "DEBUG"

    def test_settings_missing_token_raises(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Settings raises ValidationError without discord_token."""
        monkeypatch.delenv("DISCORD_TOKEN", raising=False)
        with pytest.raises(ValidationError):
            Settings(_env_file=None)  # type: ignore[call-arg]
