"""Core agent orchestration - interface-agnostic."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import structlog

from singleton.core.context import ContextFormatter
from singleton.core.types import AgentResponse, ConversationScope

if TYPE_CHECKING:
    from singleton.interface.base import InterfaceConstraints
    from singleton.llm.base import LLMClient
    from singleton.memory.store import CompositeMemoryStore

logger = structlog.get_logger()


class CoreAgent:
    """Interface-agnostic conversation orchestrator.

    This is the core "hexagon" - it knows nothing about Discord,
    CLI, Slack, or any other interface. It receives messages and
    returns responses.
    """

    def __init__(
        self,
        llm_client: LLMClient,
        memory_store: CompositeMemoryStore | None = None,
        context_limit: int = 10,
    ) -> None:
        """Initialize CoreAgent.

        Args:
            llm_client: Client for LLM generation.
            memory_store: Optional memory store for context.
            context_limit: Maximum number of context messages to retrieve.
        """
        self.llm_client = llm_client
        self.memory_store = memory_store
        self.context_limit = context_limit
        self.context_formatter = ContextFormatter()

    async def process_message(
        self,
        content: str,
        scope: ConversationScope,
        constraints: InterfaceConstraints,
        should_respond: bool = True,
    ) -> AgentResponse:
        """Process an incoming message and optionally generate a response.

        Args:
            content: The message content.
            scope: The conversation scope.
            constraints: Interface constraints for response formatting.
            should_respond: Whether to generate a response.

        Returns:
            AgentResponse with the generated content.
        """
        # Store incoming message
        if self.memory_store is not None:
            await self._store_message(scope, content, role="user")

        if not should_respond:
            return AgentResponse(content="", should_respond=False)

        # Retrieve context
        context_messages = await self._retrieve_context(scope, content)

        # Format prompt with context
        prompt = self.context_formatter.format(context_messages, content)
        system_prompt = constraints.build_system_prompt()

        # Generate response
        logger.debug("core_agent_generating", prompt_length=len(prompt))
        response = await self.llm_client.generate(prompt, system=system_prompt)

        # Store response
        if self.memory_store is not None:
            await self._store_message(scope, response, role="assistant")

        return AgentResponse(content=response, should_respond=True)

    async def _store_message(
        self,
        scope: ConversationScope,
        content: str,
        role: str,
    ) -> None:
        """Store a message in memory."""
        if self.memory_store is None:
            return

        try:
            from singleton.memory.adapters import to_message_scope

            memory_scope = to_message_scope(scope)
            await self.memory_store.store(
                scope=memory_scope,
                content=content,
                role=role,
            )
            logger.debug("message_stored", role=role)
        except Exception as e:
            logger.error("memory_store_failed", error=str(e))

    async def _retrieve_context(
        self,
        scope: ConversationScope,
        query: str,
    ) -> list[dict[str, Any]]:
        """Retrieve relevant context from memory."""
        if self.memory_store is None:
            return []

        try:
            from singleton.memory.adapters import to_message_scope

            memory_scope = to_message_scope(scope)
            return await self.memory_store.retrieve(
                scope=memory_scope,
                query=query,
                limit=self.context_limit,
            )
        except Exception as e:
            logger.error("memory_retrieve_failed", error=str(e))
            return []
