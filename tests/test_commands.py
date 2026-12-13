from typing import Callable, Dict
from unittest.mock import Mock

import sims4.commands
import pytest

from death_menu import commands
from death_menu import MOD_VERSION


def test_version_command_is_registered_and_prints_current_version(monkeypatch: pytest.MonkeyPatch) -> None:
    """When commands are registered, deathmenu.version is a Live command that prints the mod version to the session console."""
    registered: Dict[str, Callable] = {}
    expected_command_type = object()

    def command_factory(name: str, command_type: object) -> Callable:
        """Stand in for the game's Command, returning a decorator that records the command."""
        def decorate(function: Callable) -> Callable:
            """Record the function under the command name."""
            registered[name] = function
            return Mock()

        return decorate

    monkeypatch.setattr(sims4.commands.CommandType, "Live", expected_command_type, raising=False)
    command = Mock(side_effect=command_factory)
    monkeypatch.setattr(sims4.commands, "Command", command)

    output = Mock()
    cheat_output = Mock(return_value=output)
    monkeypatch.setattr(sims4.commands, "CheatOutput", cheat_output, raising=False)

    commands.register_commands()

    command.assert_called_once_with("deathmenu.version", command_type=expected_command_type)
    # The game passes the console session only to a parameter named `_connection`.
    registered["deathmenu.version"](_connection=1)
    cheat_output.assert_called_once_with(1)
    output.assert_called_once_with("DeathMenu {}".format(MOD_VERSION))
