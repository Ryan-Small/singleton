"""Tests for embedding module."""

from unittest.mock import MagicMock, patch

from singleton.config import Settings


class TestEmbeddingClientProtocol:
    """Tests for EmbeddingClient protocol compliance."""

    def test_local_client_implements_protocol(self) -> None:
        """LocalEmbeddingClient conforms to EmbeddingClient protocol."""
        from singleton.embedding.base import EmbeddingClient
        from singleton.embedding.local import LocalEmbeddingClient

        client = LocalEmbeddingClient(model_name="all-MiniLM-L6-v2")
        assert isinstance(client, EmbeddingClient)


class TestLocalEmbeddingClient:
    """Tests for LocalEmbeddingClient implementation."""

    def test_embed_returns_list_of_floats(self) -> None:
        """embed() returns a list of floats."""
        with patch(
            "singleton.embedding.local.SentenceTransformer"
        ) as mock_transformer_class:
            import numpy as np

            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([0.1, 0.2, 0.3])
            mock_transformer_class.return_value = mock_model

            from singleton.embedding.local import LocalEmbeddingClient

            client = LocalEmbeddingClient(model_name="all-MiniLM-L6-v2")
            result = client.embed("Hello world")

            assert isinstance(result, list)
            assert all(isinstance(x, float) for x in result)
            assert result == [0.1, 0.2, 0.3]

    def test_embed_calls_model_with_text(self) -> None:
        """embed() passes text to the underlying model."""
        with patch(
            "singleton.embedding.local.SentenceTransformer"
        ) as mock_transformer_class:
            import numpy as np

            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([0.1])
            mock_transformer_class.return_value = mock_model

            from singleton.embedding.local import LocalEmbeddingClient

            client = LocalEmbeddingClient(model_name="all-MiniLM-L6-v2")
            client.embed("Test input")

            mock_model.encode.assert_called_once_with("Test input")

    def test_embed_batch_returns_list_of_embeddings(self) -> None:
        """embed_batch() returns a list of embeddings."""
        with patch(
            "singleton.embedding.local.SentenceTransformer"
        ) as mock_transformer_class:
            import numpy as np

            mock_model = MagicMock()
            mock_model.encode.return_value = np.array([[0.1, 0.2], [0.3, 0.4]])
            mock_transformer_class.return_value = mock_model

            from singleton.embedding.local import LocalEmbeddingClient

            client = LocalEmbeddingClient(model_name="all-MiniLM-L6-v2")
            result = client.embed_batch(["Hello", "World"])

            assert len(result) == 2
            assert result[0] == [0.1, 0.2]
            assert result[1] == [0.3, 0.4]

    def test_uses_configured_model_name(self) -> None:
        """LocalEmbeddingClient loads the specified model."""
        with patch(
            "singleton.embedding.local.SentenceTransformer"
        ) as mock_transformer_class:
            from singleton.embedding.local import LocalEmbeddingClient

            LocalEmbeddingClient(model_name="custom-model")

            mock_transformer_class.assert_called_once_with("custom-model")


class TestGetEmbeddingClient:
    """Tests for get_embedding_client factory function."""

    def test_returns_local_client_by_default(self) -> None:
        """get_embedding_client returns LocalEmbeddingClient."""
        with patch(
            "singleton.embedding.local.SentenceTransformer"
        ):
            from singleton.embedding import get_embedding_client
            from singleton.embedding.local import LocalEmbeddingClient

            settings = Settings(
                discord_token="test-token",
                embedding_model="all-MiniLM-L6-v2",
            )

            client = get_embedding_client(settings)
            assert isinstance(client, LocalEmbeddingClient)

    def test_uses_settings_model_name(self) -> None:
        """get_embedding_client uses model from settings."""
        with patch(
            "singleton.embedding.local.SentenceTransformer"
        ) as mock_transformer_class:
            from singleton.embedding import get_embedding_client

            settings = Settings(
                discord_token="test-token",
                embedding_model="paraphrase-MiniLM-L3-v2",
            )

            get_embedding_client(settings)
            mock_transformer_class.assert_called_once_with("paraphrase-MiniLM-L3-v2")
