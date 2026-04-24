"""Interface constraints for different output channels."""

from dataclasses import dataclass


@dataclass
class InterfaceConstraints:
    """Constraints for an interface channel.

    Describes the capabilities and limitations of different output
    channels (Discord, CLI, etc.) so the LLM can tailor its
    responses appropriately.
    """

    name: str
    max_message_length: int
    supports_markdown: bool
    supports_code_blocks: bool

    def build_system_prompt(self) -> str:
        """Build a system prompt describing interface constraints.

        Returns:
            A system prompt string for the LLM.
        """
        parts = [f"You are a helpful assistant in {self.name}."]

        if self.max_message_length:
            # Leave buffer for formatting
            char_limit = int(self.max_message_length * 0.9)
            parts.append(f"Keep responses concise and under {char_limit} characters.")

        if self.supports_markdown:
            parts.append("You can use markdown formatting.")
        if self.supports_code_blocks:
            parts.append("You can use fenced code blocks.")

        parts.append("Be conversational and friendly.")
        return " ".join(parts)
