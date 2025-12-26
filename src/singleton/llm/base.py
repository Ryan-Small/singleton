"""Base LLM client protocol definition."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class LLMClient(Protocol):
    """Abstract interface for LLM providers."""

    async def generate(self, prompt: str) -> str:
        """Generate a response for the given prompt.

        Args:
            prompt: The input text to send to the LLM.

        Returns:
            The generated response text.
        """
        ...
