"""Entry point for running the agent as a module."""

import logging
import sys
from collections.abc import MutableMapping
from typing import Any

import structlog
from structlog.typing import EventDict, WrappedLogger

from singleton.config import get_settings
from singleton.core import CoreAgent
from singleton.embedding import get_embedding_client
from singleton.interface import DiscordAdapter
from singleton.llm import get_llm_client
from singleton.memory import get_memory_store


def _order_keys(
    _logger: WrappedLogger, _method_name: str, event_dict: EventDict
) -> EventDict:
    """Reorder keys so timestamp and level come first."""
    priority_keys = ["timestamp", "level", "event"]
    ordered: MutableMapping[str, Any] = {}
    for key in priority_keys:
        if key in event_dict:
            ordered[key] = event_dict.pop(key)
    ordered.update(event_dict)
    return ordered


def configure_logging(log_level: str) -> None:
    """Configure structlog for JSON output to stdout."""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _order_keys,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(logging, log_level.upper(), logging.INFO)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def main() -> int:
    """Main entry point."""
    try:
        settings = get_settings()
    except Exception as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return 1

    configure_logging(settings.log_level)

    # Build core components (memory initialized lazily on Discord's event loop)
    llm_client = get_llm_client(settings)

    # Create core agent without memory store initially
    core_agent = CoreAgent(
        llm_client=llm_client,
        memory_store=None,
        context_limit=settings.memory_context_limit,
    )

    async def init_memory_on_loop() -> None:
        """Initialize memory store on Discord's event loop."""
        if not settings.memory_enabled:
            return

        embedding_client = get_embedding_client(settings)
        memory_store = await get_memory_store(settings, embedding_client)
        core_agent.memory_store = memory_store

    # Create and run Discord adapter with setup hook for memory init
    adapter = DiscordAdapter(settings, core_agent, setup_hook=init_memory_on_loop)
    adapter.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
