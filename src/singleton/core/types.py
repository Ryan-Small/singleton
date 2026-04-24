"""Core domain types for the agent."""

from dataclasses import dataclass


@dataclass
class ConversationScope:
    """Interface-agnostic conversation scope.

    Attributes:
        user_id: Unique identifier for the user.
        conversation_id: Identifier for the conversation channel/thread/session.
        context_id: Optional parent context (guild, workspace, etc.). None for DMs.
    """

    user_id: str
    conversation_id: str
    context_id: str | None = None


@dataclass
class AgentResponse:
    """Response from the core agent.

    Attributes:
        content: The response text.
        should_respond: Whether a response should be sent to the user.
    """

    content: str
    should_respond: bool = True
