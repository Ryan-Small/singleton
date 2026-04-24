"""LLM client module."""

from singleton.config import Settings
from singleton.llm.base import LLMClient
from singleton.llm.bedrock import BedrockClient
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
    """
    provider = settings.llm_provider

    if provider == "ollama":
        return OllamaClient(host=settings.ollama_host, model=settings.ollama_model)
    elif provider == "bedrock":
        return BedrockClient(
            region=settings.aws_region, model_id=settings.bedrock_model
        )
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")
