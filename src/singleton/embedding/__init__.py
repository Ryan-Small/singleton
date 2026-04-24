"""Embedding client module."""

from singleton.config import Settings
from singleton.embedding.base import EmbeddingClient
from singleton.embedding.local import LocalEmbeddingClient

__all__ = ["EmbeddingClient", "get_embedding_client"]


def get_embedding_client(settings: Settings) -> EmbeddingClient:
    """Factory to create embedding client based on configuration.

    Args:
        settings: Application settings with embedding configuration.

    Returns:
        An embedding client instance.
    """
    return LocalEmbeddingClient(model_name=settings.embedding_model)
