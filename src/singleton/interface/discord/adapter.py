"""Discord adapter - bridges Discord events to CoreAgent."""

from __future__ import annotations

import signal
import sys
from collections.abc import Awaitable, Callable
from types import FrameType
from typing import TYPE_CHECKING

import discord
import structlog
from discord.ext import commands

from singleton.config import Settings
from singleton.core.types import ConversationScope
from singleton.interface.base import InterfaceConstraints

if TYPE_CHECKING:
    from singleton.core.agent import CoreAgent

logger = structlog.get_logger()

# Type alias for async setup hooks
SetupHook = Callable[[], Awaitable[None]]

# Discord-specific constraints
DISCORD_CONSTRAINTS = InterfaceConstraints(
    name="Discord",
    max_message_length=2000,
    supports_markdown=True,
    supports_code_blocks=True,
)


class DiscordAdapter:
    """Thin adapter that bridges Discord events to CoreAgent."""

    def __init__(
        self,
        settings: Settings,
        core_agent: CoreAgent,
        setup_hook: SetupHook | None = None,
    ) -> None:
        """Initialize DiscordAdapter.

        Args:
            settings: Application settings.
            core_agent: The core agent for message processing.
            setup_hook: Optional async function to run on Discord's event loop
                before the bot starts processing events. Use this to initialize
                resources that need to be on the same event loop as Discord.
        """
        self.settings = settings
        self.core_agent = core_agent
        self.constraints = DISCORD_CONSTRAINTS
        self._setup_hook = setup_hook
        self.bot = self._create_bot()

    def _create_bot(self) -> commands.Bot:
        """Create and configure the Discord bot."""
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True

        bot = commands.Bot(
            command_prefix=self.settings.command_prefix,
            intents=intents,
        )

        # Set up async initialization hook if provided
        if self._setup_hook is not None:
            bot.setup_hook = self._setup_hook

        self._register_handlers(bot)
        return bot

    def _register_handlers(self, bot: commands.Bot) -> None:
        """Register Discord event handlers."""

        @bot.event  # type: ignore[untyped-decorator]
        async def on_connect() -> None:
            logger.info("discord_websocket_connected")

        @bot.event  # type: ignore[untyped-decorator]
        async def on_ready() -> None:
            if bot.user:
                logger.info(
                    "discord_ready",
                    user=str(bot.user),
                    guild_count=len(bot.guilds),
                )

        @bot.event  # type: ignore[untyped-decorator]
        async def on_disconnect() -> None:
            logger.warning("discord_disconnected")

        @bot.event  # type: ignore[untyped-decorator]
        async def on_resumed() -> None:
            logger.info("discord_resumed")

        @bot.event  # type: ignore[untyped-decorator]
        async def on_error(event: str, *args: object, **kwargs: object) -> None:
            logger.exception("discord_error", event=event)

        @bot.event  # type: ignore[untyped-decorator]
        async def on_message(message: discord.Message) -> None:
            await self._handle_message(message)
            await bot.process_commands(message)

        @bot.command(name="ping")  # type: ignore[untyped-decorator]
        async def ping_command(ctx: commands.Context[commands.Bot]) -> None:
            """Respond to a ping command."""
            logger.info(
                "command_received",
                command="ping",
                author=str(ctx.author),
                guild=str(ctx.guild) if ctx.guild else "DM",
            )
            await ctx.send("Pong! I received your command.")

    async def _handle_message(self, message: discord.Message) -> None:
        """Convert Discord message and delegate to CoreAgent."""
        # Ignore self
        if message.author == self.bot.user:
            return

        # Ignore commands
        if message.content.startswith(self.settings.command_prefix):
            return

        # Convert to core types
        scope = self._build_scope(message)

        # Determine if we should respond
        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mention = self.bot.user is not None and self.bot.user.mentioned_in(message)
        should_respond = is_dm or is_mention

        if should_respond:
            logger.info(
                "message_received",
                author=str(message.author),
                channel_type="dm" if is_dm else "mention",
                content=message.content[:100],
            )

        try:
            async with message.channel.typing():
                response = await self.core_agent.process_message(
                    content=message.content,
                    scope=scope,
                    constraints=self.constraints,
                    should_respond=should_respond,
                )

            if response.should_respond and response.content:
                await message.channel.send(response.content)

        except Exception as e:
            logger.error("message_handling_failed", error=str(e))
            if should_respond:
                await message.channel.send(
                    "Sorry, I'm having trouble processing your request."
                )

    def _build_scope(self, message: discord.Message) -> ConversationScope:
        """Convert Discord message to ConversationScope."""
        return ConversationScope(
            user_id=str(message.author.id),
            conversation_id=str(message.channel.id),
            context_id=str(message.guild.id) if message.guild else None,
        )

    def run(self) -> None:
        """Run the Discord bot with graceful shutdown handling."""

        def handle_signal(signum: int, frame: FrameType | None) -> None:
            logger.info("shutdown_signal_received", signal=signum)
            sys.exit(0)

        signal.signal(signal.SIGTERM, handle_signal)
        signal.signal(signal.SIGINT, handle_signal)

        logger.info("discord_adapter_starting", log_level=self.settings.log_level)
        self.bot.run(self.settings.discord_token, log_handler=None)
