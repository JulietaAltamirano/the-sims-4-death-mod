import importlib
from typing import List

import pytest

from death_menu import commands
from death_menu import log
from death_menu import MOD_VERSION


def test_main_logs_version_and_registers_commands(monkeypatch: pytest.MonkeyPatch) -> None:
    """When the mod is imported, it logs its version and then registers the commands."""
    messages: List[str] = []
    monkeypatch.setattr(log, "log", messages.append)
    monkeypatch.setattr(commands, "register_commands", lambda: messages.append("registered"))

    main = importlib.import_module("death_menu.main")
    importlib.reload(main)

    assert messages[-2:] == ["DeathMenu {}".format(MOD_VERSION), "registered"]


def test_main_logs_registration_traceback_without_raising(monkeypatch: pytest.MonkeyPatch) -> None:
    """When command registration fails, the traceback is logged and the import does not raise."""
    messages: List[str] = []

    def fail_registration() -> None:
        """Fail as a broken command registration would."""
        raise ValueError("registration failed")

    monkeypatch.setattr(log, "log", messages.append)
    monkeypatch.setattr(commands, "register_commands", fail_registration)

    main = importlib.import_module("death_menu.main")
    importlib.reload(main)

    assert messages[-2] == "DeathMenu {}".format(MOD_VERSION)
    assert "ValueError: registration failed" in messages[-1]
    assert messages[-1].startswith("Traceback")
