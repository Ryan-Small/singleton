"""Core agent module - interface-agnostic orchestration logic."""

from singleton.core.agent import CoreAgent
from singleton.core.context import ContextFormatter
from singleton.core.types import AgentResponse, ConversationScope

__all__ = ["AgentResponse", "ContextFormatter", "ConversationScope", "CoreAgent"]
