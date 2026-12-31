import ast
from pathlib import Path

import pytest
import sims4.localization

from death_menu import localization


SOURCES = Path(__file__).resolve().parents[1] / "src"
GAME_LOCALIZATION = "sims4.localization"


def imports_game_localization(source_path: Path) -> bool:
    """Tell whether a source file imports the game's localization module, or anything from it."""
    imported = []
    for node in ast.walk(ast.parse(source_path.read_bytes())):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.extend("{}.{}".format(node.module, alias.name) for alias in node.names)
    return any(name == GAME_LOCALIZATION or name.startswith(GAME_LOCALIZATION + ".") for name in imported)


def test_string_is_created_from_its_table_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """When a localized string is requested for a key, it is the string the game creates for that key."""
    created = []
    monkeypatch.setattr(sims4.localization, "_create_localized_string", lambda key: created.append(key) or "localized")

    assert localization.localized_string(0x188931FD) == "localized"
    assert created == [0x188931FD]


def test_only_the_localization_module_reaches_the_game_localization() -> None:
    """When the mod's sources are read, only localization.py imports the game's localization, which can also show raw text."""
    importers = [path.relative_to(SOURCES).as_posix() for path in SOURCES.rglob("*.py") if imports_game_localization(path)]

    assert importers == ["death_menu/localization.py"]
