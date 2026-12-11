import importlib
from typing import List

import pytest

from death_menu import commands
from death_menu import log
from death_menu import MOD_VERSION


def test_main_logs_version_and_registers_commands(monkeypatch: pytest.MonkeyPatch) -> None:
    messages: List[str] = []
    monkeypatch.setattr(log, "log", messages.append)
    monkeypatch.setattr(commands, "register_commands", lambda: messages.append("registered"))

    main = importlib.import_module("death_menu.main")
    importlib.reload(main)

    assert messages[-2:] == ["DeathMenu {}".format(MOD_VERSION), "registered"]


def test_main_logs_registration_traceback_without_raising(monkeypatch: pytest.MonkeyPatch) -> None:
    messages: List[str] = []

    def fail_registration() -> None:
        raise ValueError("registration failed")

    monkeypatch.setattr(log, "log", messages.append)
    monkeypatch.setattr(commands, "register_commands", fail_registration)

    main = importlib.import_module("death_menu.main")
    importlib.reload(main)

    assert messages[-2] == "DeathMenu {}".format(MOD_VERSION)
    assert "ValueError: registration failed" in messages[-1]
    assert messages[-1].startswith("Traceback")
