import importlib
from typing import List

import pytest

from death_menu import commands
from death_menu import interaction_registry
from death_menu import log
from death_menu import MOD_VERSION


@pytest.fixture
def messages(monkeypatch: pytest.MonkeyPatch) -> List[str]:
    """Record the log messages and both registrations, in the order they happen."""
    events: List[str] = []
    monkeypatch.setattr(log, "log", events.append)
    monkeypatch.setattr(commands, "register_commands", lambda: events.append("commands"))
    monkeypatch.setattr(interaction_registry, "register_load_callbacks", lambda: events.append("menu"))
    return events


def import_main() -> None:
    """Run the mod's startup code, even if the module was already imported."""
    main = importlib.import_module("death_menu.main")
    importlib.reload(main)


def test_main_logs_version_and_registers_commands_and_menu(messages: List[str]) -> None:
    """When the mod is imported, it logs its version and then registers the commands and the menu."""
    import_main()

    assert messages[-3:] == ["DeathMenu {}".format(MOD_VERSION), "commands", "menu"]


def test_failed_command_registration_is_logged_and_the_menu_still_registers(
    monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When command registration fails, the traceback is logged and the menu is still registered."""

    def fail_registration() -> None:
        """Fail as a broken command registration would."""
        raise ValueError("registration failed")

    monkeypatch.setattr(commands, "register_commands", fail_registration)

    import_main()

    assert messages[-3] == "DeathMenu {}".format(MOD_VERSION)
    assert messages[-2].startswith("Traceback")
    assert "ValueError: registration failed" in messages[-2]
    assert messages[-1] == "menu"


def test_failed_menu_registration_is_logged_and_the_commands_stay(
    monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When the menu registration fails, the traceback is logged and the commands stay registered."""

    def fail_registration() -> None:
        """Fail as a broken menu registration would."""
        raise RuntimeError("no managers")

    monkeypatch.setattr(interaction_registry, "register_load_callbacks", fail_registration)

    import_main()

    assert messages[-2] == "commands"
    assert messages[-1].startswith("Traceback")
    assert "RuntimeError: no managers" in messages[-1]
