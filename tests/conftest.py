"""Replace game modules with mocks so tests can run outside The Sims 4.

The Sims 4 includes its own Python packages (sims4, services, interactions, etc.),
which cannot be installed with pip. This file registers a finder that returns a
fake module with every attribute set to a MagicMock when the mod imports one of
these packages.

The mocks do not imitate any real API. If a test needs specific game behavior,
configure it in the test itself (for example, with monkeypatch). Add any other
game package imported by the mod to GAME_PACKAGES.

Note: The game has its own enum module (with enum.Int, etc.) that shadows the
standard library version. It is not mocked because pytest uses the standard
library version; if the mod needs it, wrap it in a mod-owned module and mock
that instead.
"""
import importlib
import importlib.abc
import importlib.machinery
import sys
from pathlib import Path
from types import ModuleType
from typing import Iterator, List, Optional, Sequence
from unittest.mock import MagicMock, Mock

import pytest

from interaction_fakes import FakeFlexMethod, FakeImmediateSuperInteraction

# CI does not put the repository root on the path, where the build-time package lives.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

INTERACTION_MODULE_NAME = "death_menu.death_interaction"
GAME_PACKAGES = {
    "sims4",
    "services",
    "interactions",
    "routing",
    "sims",
    "objects",
    "event_testing",
    "singletons",
    "ui",
    "distributor",
    "zone",
    "date_and_time",
    "element_utils",
    "elements",
}


# Class responsibility: Create mock modules for imports from the game.
class _GameStubLoader(importlib.abc.Loader):
    def create_module(self, spec: importlib.machinery.ModuleSpec) -> None:
        """Let the import system create the default empty module."""
        return None  # Use the default empty module.

    def exec_module(self, module: ModuleType) -> None:
        """Give the module a mock for each attribute read from it."""
        mocks = {}

        def __getattr__(attr: str) -> MagicMock:
            """Return the mock for an attribute, creating it the first time."""
            if attr.startswith("__"):
                raise AttributeError(attr)
            if attr not in mocks:
                mocks[attr] = MagicMock(name="{}.{}".format(module.__name__, attr))
            return mocks[attr]

        module.__getattr__ = __getattr__  # PEP 562 has been available since Python 3.7.


# Class responsibility: Intercept game package imports and load their mocks.
class _GameStubFinder(importlib.abc.MetaPathFinder):
    def find_spec(
        self, fullname: str, path: Optional[Sequence[str]] = None, target: Optional[ModuleType] = None
    ) -> Optional[importlib.machinery.ModuleSpec]:
        """Return a stub spec for game packages and None for any other import."""
        if fullname.split(".")[0] not in GAME_PACKAGES:
            return None
        return importlib.machinery.ModuleSpec(fullname, _GameStubLoader(), is_package=True)


sys.meta_path.insert(0, _GameStubFinder())


@pytest.fixture
def death_interaction(monkeypatch: pytest.MonkeyPatch) -> Iterator[ModuleType]:
    """Import the module under test with a fake base class and flexmethod, and mocks for TestResult and the pairs."""
    # Imported here because these need the finder above.
    import sims4.utils
    from death_menu import death_manager

    # Subclassing a mock yields a mock, and so does decorating with one, so both must be real before the import.
    base_module = importlib.import_module("interactions.base.immediate_interaction")
    monkeypatch.setattr(base_module, "ImmediateSuperInteraction", FakeImmediateSuperInteraction)
    monkeypatch.setattr(sims4.utils, "flexmethod", FakeFlexMethod)
    sys.modules.pop(INTERACTION_MODULE_NAME, None)
    module = importlib.import_module(INTERACTION_MODULE_NAME)
    monkeypatch.setattr(module, "TestResult", Mock(name="TestResult"))
    monkeypatch.setattr(module, "AffordanceObjectPair", Mock(name="AffordanceObjectPair"))
    # The default mock would report a death interaction, so every Sim would look like it is dying.
    monkeypatch.setattr(death_manager, "get_death_interaction", Mock(return_value=None))
    # The fake Sims cannot run the game's tests, so the game accepts every death unless a test says otherwise.
    monkeypatch.setattr(death_manager, "game_refusal_reason", Mock(return_value=None))
    yield module
    sys.modules.pop(INTERACTION_MODULE_NAME, None)


@pytest.fixture
def messages(monkeypatch: pytest.MonkeyPatch) -> List[str]:
    """Capture the log messages instead of writing them to a file."""
    from death_menu import log

    written: List[str] = []
    monkeypatch.setattr(log, "log", written.append)
    return written
