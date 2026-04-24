"""Ollama LLM client implementation."""

import time

import ollama
import structlog


class OllamaClient:
    """LLM client using Ollama as the backend."""

    def __init__(self, host: str, model: str) -> None:
        """Initialize OllamaClient.

        Args:
            host: The Ollama server URL (e.g., http://localhost:11434).
            model: The model name to use for generation.
        """
        self.host = host
        self.model = model
        self.logger = structlog.get_logger()

    async def generate(self, prompt: str, system: str | None = None) -> str:
        """Generate a response using Ollama.

        Args:
            prompt: The input text to send to the LLM.
            system: Optional system prompt to set context.

        Returns:
            The generated response text.

        Raises:
            ConnectionError: If unable to connect to Ollama server.
        """
        self.logger.info("llm_request_started", provider="ollama", model=self.model)
        start = time.monotonic()

        try:
            client = ollama.AsyncClient(host=self.host)
            response = await client.generate(
                model=self.model,
                prompt=prompt,
                system=system if system else "",
            )
            duration = time.monotonic() - start

            self.logger.info(
                "llm_request_completed",
                provider="ollama",
                model=self.model,
                duration_seconds=round(duration, 2),
            )

            return str(response["response"])

        except Exception as e:
            self.logger.error(
                "llm_request_failed",
                provider="ollama",
                error=str(e),
            )
            raise
