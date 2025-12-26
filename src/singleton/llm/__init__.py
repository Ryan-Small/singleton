"""LLM client module."""

from singleton.config import Settings
from singleton.llm.base import LLMClient
from singleton.llm.ollama import OllamaClient

__all__ = ["LLMClient", "get_llm_client"]


def get_llm_client(settings: Settings) -> LLMClient:
    """Factory to create LLM client based on configuration.

    Args:
        settings: Application settings with LLM configuration.

    Returns:
        An LLM client instance.

    Raises:
        ValueError: If the provider is unknown.
        NotImplementedError: If the provider is not yet implemented.
    """
    provider = settings.llm_provider

    if provider == "ollama":
        return OllamaClient(host=settings.ollama_host, model=settings.ollama_model)
    elif provider == "bedrock":
        raise NotImplementedError("Bedrock provider not yet implemented")
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")
