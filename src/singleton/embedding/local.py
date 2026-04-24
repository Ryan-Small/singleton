"""Local embedding client using sentence-transformers."""

from typing import cast

from sentence_transformers import SentenceTransformer


class LocalEmbeddingClient:
    """Embedding client using local sentence-transformers model."""

    def __init__(self, model_name: str) -> None:
        """Initialize LocalEmbeddingClient.

        Args:
            model_name: The name of the sentence-transformers model to use.
        """
        self.model_name = model_name
        self._model = SentenceTransformer(model_name)

    def embed(self, text: str) -> list[float]:
        """Generate embedding for a single text.

        Args:
            text: The input text to embed.

        Returns:
            A list of floats representing the embedding vector.
        """
        embedding = self._model.encode(text)
        return cast(list[float], embedding.tolist())

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts.

        Args:
            texts: A list of input texts to embed.

        Returns:
            A list of embedding vectors.
        """
        embeddings = self._model.encode(texts)
        return cast(list[list[float]], embeddings.tolist())
