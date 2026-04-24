"""Adapters for converting between core and memory types."""

from singleton.core.types import ConversationScope
from singleton.memory.base import MessageScope


def to_message_scope(scope: ConversationScope) -> MessageScope:
    """Convert a core ConversationScope to a memory MessageScope.

    Args:
        scope: The core conversation scope.

    Returns:
        A MessageScope for memory operations.
    """
    return MessageScope(
        user_id=int(scope.user_id),
        channel_id=int(scope.conversation_id),
        guild_id=int(scope.context_id) if scope.context_id else None,
        is_dm=scope.context_id is None,
    )
