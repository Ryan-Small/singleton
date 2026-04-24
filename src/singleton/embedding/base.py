"""Base embedding client protocol definition."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class EmbeddingClient(Protocol):
    """Abstract interface for embedding providers."""

    def embed(self, text: str) -> list[float]:
        """Generate embedding for a single text.

        Args:
            text: The input text to embed.

        Returns:
            A list of floats representing the embedding vector.
        """
        ...

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts.

        Args:
            texts: A list of input texts to embed.

        Returns:
            A list of embedding vectors.
        """
        ...
