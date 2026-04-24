"""Interface abstractions for different output channels."""

from singleton.interface.base import InterfaceConstraints
from singleton.interface.discord import DiscordAdapter

__all__ = ["DiscordAdapter", "InterfaceConstraints"]
