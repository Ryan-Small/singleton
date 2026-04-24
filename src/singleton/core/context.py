"""Context formatting for LLM prompts."""

from typing import Any


class ContextFormatter:
    """Formats conversation context for LLM prompts."""

    def format(
        self,
        messages: list[dict[str, Any]],
        current_message: str,
    ) -> str:
        """Format retrieved context into a prompt.

        Args:
            messages: List of previous messages with 'role' and 'content' keys.
            current_message: The current user message.

        Returns:
            Formatted prompt string with context.
        """
        if not messages:
            return current_message

        context_lines = []
        for msg in reversed(messages):  # Oldest first
            role = msg.get("role", "user")
            content = msg.get("content", "")
            context_lines.append(f"{role}: {content}")

        context_str = "\n".join(context_lines)
        return (
            f"Previous conversation:\n{context_str}\n\n"
            f"Current message: {current_message}"
        )
