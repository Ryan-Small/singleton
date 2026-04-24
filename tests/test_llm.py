"""Tests for LLM module."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from singleton.config import Settings
from singleton.llm.ollama import OllamaClient


class TestLLMClientProtocol:
    """Tests for LLMClient protocol compliance."""

    def test_ollama_client_implements_protocol(self) -> None:
        """OllamaClient conforms to LLMClient protocol."""
        from singleton.llm.base import LLMClient
        from singleton.llm.ollama import OllamaClient

        client = OllamaClient(host="http://localhost:11434", model="llama3.2")
        # Protocol check - if this doesn't raise, it implements the protocol
        assert isinstance(client, LLMClient)


class TestOllamaClient:
    """Tests for OllamaClient implementation."""

    @pytest.fixture
    def ollama_client(self) -> OllamaClient:
        """Create OllamaClient for testing."""
        return OllamaClient(host="http://localhost:11434", model="llama3.2")

    async def test_generate_returns_response(
        self, ollama_client: OllamaClient
    ) -> None:
        """generate() returns the LLM response text."""
        mock_response = {"response": "Hello, I am an AI assistant."}

        with patch("singleton.llm.ollama.ollama.AsyncClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.generate = AsyncMock(return_value=mock_response)
            mock_client_class.return_value = mock_client

            result = await ollama_client.generate("Hello")

            assert result == "Hello, I am an AI assistant."
            mock_client.generate.assert_called_once_with(
                model="llama3.2", prompt="Hello", system=""
            )

    async def test_generate_uses_configured_model(self) -> None:
        """generate() uses the model specified in constructor."""
        from singleton.llm.ollama import OllamaClient

        client = OllamaClient(host="http://localhost:11434", model="mistral")
        mock_response = {"response": "Test response"}

        with patch("singleton.llm.ollama.ollama.AsyncClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.generate = AsyncMock(return_value=mock_response)
            mock_client_class.return_value = mock_client

            await client.generate("Test prompt")

            mock_client.generate.assert_called_once_with(
                model="mistral", prompt="Test prompt", system=""
            )

    async def test_generate_uses_configured_host(self) -> None:
        """generate() connects to the configured host."""
        from singleton.llm.ollama import OllamaClient

        client = OllamaClient(host="http://custom-host:8080", model="llama3.2")
        mock_response = {"response": "Test"}

        with patch("singleton.llm.ollama.ollama.AsyncClient") as mock_client_class:
            mock_client = MagicMock()
            mock_client.generate = AsyncMock(return_value=mock_response)
            mock_client_class.return_value = mock_client

            await client.generate("Test")

            mock_client_class.assert_called_once_with(host="http://custom-host:8080")

    async def test_generate_logs_request_started(
        self, ollama_client: OllamaClient
    ) -> None:
        """generate() logs when request starts."""
        mock_response = {"response": "Test"}

        with (
            patch("singleton.llm.ollama.ollama.AsyncClient") as mock_client_class,
            patch("singleton.llm.ollama.structlog.get_logger") as mock_get_logger,
        ):
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_client = MagicMock()
            mock_client.generate = AsyncMock(return_value=mock_response)
            mock_client_class.return_value = mock_client

            # Recreate client to get mocked logger
            from singleton.llm.ollama import OllamaClient

            client = OllamaClient(host="http://localhost:11434", model="llama3.2")
            await client.generate("Test")

            mock_logger.info.assert_any_call(
                "llm_request_started", provider="ollama", model="llama3.2"
            )

    async def test_generate_logs_request_completed(
        self, ollama_client: OllamaClient
    ) -> None:
        """generate() logs when request completes with duration."""
        mock_response = {"response": "Test"}

        with (
            patch("singleton.llm.ollama.ollama.AsyncClient") as mock_client_class,
            patch("singleton.llm.ollama.structlog.get_logger") as mock_get_logger,
        ):
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_client = MagicMock()
            mock_client.generate = AsyncMock(return_value=mock_response)
            mock_client_class.return_value = mock_client

            from singleton.llm.ollama import OllamaClient

            client = OllamaClient(host="http://localhost:11434", model="llama3.2")
            await client.generate("Test prompt here")

            # Check that completion was logged with expected fields
            completed_calls = [
                call
                for call in mock_logger.info.call_args_list
                if call[0][0] == "llm_request_completed"
            ]
            assert len(completed_calls) == 1
            call_kwargs = completed_calls[0][1]
            assert call_kwargs["provider"] == "ollama"
            assert call_kwargs["model"] == "llama3.2"
            assert "duration_seconds" in call_kwargs

    async def test_generate_logs_error_on_failure(
        self, ollama_client: OllamaClient
    ) -> None:
        """generate() logs error when request fails."""
        with (
            patch("singleton.llm.ollama.ollama.AsyncClient") as mock_client_class,
            patch("singleton.llm.ollama.structlog.get_logger") as mock_get_logger,
        ):
            mock_logger = MagicMock()
            mock_get_logger.return_value = mock_logger
            mock_client = MagicMock()
            mock_client.generate = AsyncMock(side_effect=ConnectionError("Failed"))
            mock_client_class.return_value = mock_client

            from singleton.llm.ollama import OllamaClient

            client = OllamaClient(host="http://localhost:11434", model="llama3.2")

            with pytest.raises(ConnectionError):
                await client.generate("Test")

            mock_logger.error.assert_called_once()
            error_call = mock_logger.error.call_args
            assert error_call[0][0] == "llm_request_failed"
            assert error_call[1]["provider"] == "ollama"


class TestGetLLMClient:
    """Tests for get_llm_client factory function."""

    def test_get_llm_client_returns_ollama_by_default(self) -> None:
        """get_llm_client returns OllamaClient when provider is ollama."""
        from singleton.llm import get_llm_client
        from singleton.llm.ollama import OllamaClient

        settings = Settings(
            discord_token="test-token",
            llm_provider="ollama",
            ollama_host="http://localhost:11434",
            ollama_model="llama3.2",
        )

        client = get_llm_client(settings)
        assert isinstance(client, OllamaClient)

    def test_get_llm_client_uses_settings_values(self) -> None:
        """get_llm_client passes settings to OllamaClient."""
        from singleton.llm import get_llm_client
        from singleton.llm.ollama import OllamaClient

        settings = Settings(
            discord_token="test-token",
            llm_provider="ollama",
            ollama_host="http://custom:8080",
            ollama_model="mistral",
        )

        client = get_llm_client(settings)
        assert isinstance(client, OllamaClient)
        assert client.host == "http://custom:8080"
        assert client.model == "mistral"

    def test_get_llm_client_raises_for_unknown_provider(self) -> None:
        """get_llm_client raises ValueError for unknown provider."""
        from singleton.llm import get_llm_client

        settings = Settings(
            discord_token="test-token",
            llm_provider="unknown",
            ollama_host="http://localhost:11434",
            ollama_model="llama3.2",
        )

        with pytest.raises(ValueError, match="Unknown LLM provider"):
            get_llm_client(settings)

    def test_get_llm_client_returns_bedrock_client(self) -> None:
        """get_llm_client returns BedrockClient when provider is bedrock."""
        from singleton.llm import get_llm_client
        from singleton.llm.bedrock import BedrockClient

        settings = Settings(
            discord_token="test-token",
            llm_provider="bedrock",
            aws_region="us-east-1",
            bedrock_model="anthropic.claude-3-5-sonnet-20241022-v2:0",
        )

        client = get_llm_client(settings)
        assert isinstance(client, BedrockClient)
