"""Discord agent setup and event handlers."""

import signal
import sys
from types import FrameType

import discord
import structlog
from discord.ext import commands

from singleton.config import Settings
from singleton.llm.base import LLMClient

logger = structlog.get_logger()


def create_agent(settings: Settings, llm_client: LLMClient) -> commands.Bot:
    """Create and configure the Discord agent."""
    intents = discord.Intents.default()
    intents.members = True
    intents.message_content = True

    prefix = settings.command_prefix
    agent = commands.Bot(command_prefix=prefix, intents=intents)

    @agent.event
    async def on_connect() -> None:
        logger.info("agent_websocket_connected")

    @agent.event
    async def on_ready() -> None:
        if agent.user:
            logger.info(
                "agent_ready",
                user=str(agent.user),
                guild_count=len(agent.guilds),
            )

    @agent.event
    async def on_disconnect() -> None:
        logger.warning("agent_disconnected")

    @agent.event
    async def on_resumed() -> None:
        logger.info("agent_resumed")

    @agent.event
    async def on_error(event: str, *args: object, **kwargs: object) -> None:
        logger.exception("agent_error", event=event)

    @agent.event
    async def on_message(message: discord.Message) -> None:
        # Ignore messages from the agent itself
        if message.author == agent.user:
            return

        # Ignore commands (let the command handler process them)
        if message.content.startswith(prefix):
            await agent.process_commands(message)
            return

        # Check if this is a DM or a mention
        is_dm = isinstance(message.channel, discord.DMChannel)
        is_mention = agent.user is not None and agent.user.mentioned_in(message)

        if is_dm or is_mention:
            logger.info(
                "direct_message_received",
                author=str(message.author),
                channel_type="dm" if is_dm else "mention",
                content=message.content[:100],
            )

            try:
                async with message.channel.typing():
                    response = await llm_client.generate(message.content)
                await message.channel.send(response)
            except Exception as e:
                logger.error("llm_response_failed", error=str(e))
                await message.channel.send(
                    "Sorry, I'm having trouble processing your request right now."
                )

    @agent.command(name="ping")
    async def ping_command(ctx: commands.Context[commands.Bot]) -> None:
        """Respond to a ping command."""
        logger.info(
            "command_received",
            command="ping",
            author=str(ctx.author),
            guild=str(ctx.guild) if ctx.guild else "DM",
        )
        await ctx.send("Pong! I received your command.")

    return agent


def run_agent(settings: Settings, llm_client: LLMClient) -> None:
    """Run the agent with graceful shutdown handling."""
    agent = create_agent(settings, llm_client)

    def handle_signal(signum: int, frame: FrameType | None) -> None:
        logger.info("shutdown_signal_received", signal=signum)
        sys.exit(0)

    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)

    logger.info("agent_starting", log_level=settings.log_level)
    agent.run(settings.discord_token, log_handler=None)
