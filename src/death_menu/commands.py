"""Register console commands exposed by the mod."""

from typing import Optional

import sims4.commands

from death_menu import MOD_VERSION


def show_version(_connection: Optional[int] = None) -> None:
    """Print the installed mod version to the game console."""
    output = sims4.commands.CheatOutput(_connection)
    output("DeathMenu {}".format(MOD_VERSION))


def register_commands() -> None:
    """Register the mod's console commands."""
    sims4.commands.Command(
        "deathmenu.version",
        command_type=sims4.commands.CommandType.Live,
    )(show_version)
