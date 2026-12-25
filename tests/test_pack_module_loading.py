import sys
from pathlib import Path
from typing import Iterator, List

import pytest

from death_menu import pack_modules
from death_menu.pack_modules import base_game


FAKE_PREFIX = "fake_deaths_"


@pytest.fixture
def module_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Let pack_modules also import from a temporary folder, and forget what was imported from it."""
    monkeypatch.setattr(pack_modules, "__path__", list(pack_modules.__path__) + [str(tmp_path)])
    yield tmp_path
    for name in [name for name in sys.modules if FAKE_PREFIX in name]:
        del sys.modules[name]


def add_module(folder: Path, name: str, source: str) -> str:
    """Write a fake death module in the folder and return its name."""
    (folder / "{}{}.py".format(FAKE_PREFIX, name)).write_text(source, encoding="utf-8")
    return FAKE_PREFIX + name


@pytest.mark.parametrize(
    "source, error",
    [
        ("raise RuntimeError('broken module')", "RuntimeError: broken module"),
        ("OTHER = ()", "AttributeError"),
        ("ENTRIES = []", "TypeError: ENTRIES is not a tuple"),
        (None, "ModuleNotFoundError"),
    ],
    ids=["raises_on_import", "no_entries", "not_a_tuple", "missing_module"],
)
def test_bad_module_is_logged_and_the_rest_load(
    module_folder: Path, monkeypatch: pytest.MonkeyPatch, messages: List[str], source: str, error: str
) -> None:
    """When one module cannot give its entries, its name and error are logged and the modules around it still load."""
    bad = FAKE_PREFIX + "bad" if source is None else add_module(module_folder, "bad", source)
    last = add_module(module_folder, "last", "ENTRIES = ('last',)")
    monkeypatch.setattr(pack_modules, "MODULE_NAMES", ("base_game", bad, last))

    assert pack_modules.load_entries() == base_game.ENTRIES + ("last",)
    assert len(messages) == 1
    assert repr(bad) in messages[0] and error in messages[0]


def test_entries_follow_the_order_of_the_module_names(
    module_folder: Path, monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When the listed order is not the alphabetical one, the entries follow the listed order."""
    second = add_module(module_folder, "a", "ENTRIES = ('second',)")
    first = add_module(module_folder, "b", "ENTRIES = ('first',)")
    monkeypatch.setattr(pack_modules, "MODULE_NAMES", (first, second))

    assert pack_modules.load_entries() == ("first", "second")
    assert messages == []


def test_every_module_of_the_folder_is_listed() -> None:
    """When the folder is read, each of its modules is in MODULE_NAMES, so none is left out of the menu."""
    folder = Path(pack_modules.__file__).parent
    module_names = {path.stem for path in folder.glob("*.py")} - {"__init__"}

    assert module_names == set(pack_modules.MODULE_NAMES)
