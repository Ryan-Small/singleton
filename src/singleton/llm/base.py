"""Base LLM client protocol definition."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class LLMClient(Protocol):
    """Abstract interface for LLM providers."""

    async def generate(self, prompt: str, system: str | None = None) -> str:
        """Generate a response for the given prompt.

        Args:
            prompt: The input text to send to the LLM.
            system: Optional system prompt to set context.

        Returns:
            The generated response text.
        """
        ...
