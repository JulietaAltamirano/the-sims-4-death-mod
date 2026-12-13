import importlib
import sys
from types import ModuleType, SimpleNamespace
from typing import Any, Generator, Iterator, List
from unittest.mock import Mock

import pytest

from death_menu import log


MODULE_NAME = "death_menu.death_interaction"
PIE_MENU = "pie_menu"


# Class responsibility: Stand in for the game's ImmediateSuperInteraction, which tests cannot import.
class FakeImmediateSuperInteraction:
    @classmethod
    def _test(cls, target: Any, context: Any, **kwargs: Any) -> str:
        """Stand in for the game's tests, echoing the names of the extra arguments received."""
        return "base test result {}".format(sorted(kwargs))

    def _run_interaction_gen(self, timeline: Any) -> Generator[None, None, str]:
        """Stand in for the game's run step, yielding once before it finishes."""
        yield
        return "base run result"


@pytest.fixture
def death_interaction(monkeypatch: pytest.MonkeyPatch) -> Iterator[ModuleType]:
    """Import the module under test with a fake base class and a mock TestResult."""
    # Subclassing a mock yields a mock, so the base class must be real before the module is imported.
    base_module = importlib.import_module("interactions.base.immediate_interaction")
    monkeypatch.setattr(base_module, "ImmediateSuperInteraction", FakeImmediateSuperInteraction)
    sys.modules.pop(MODULE_NAME, None)
    module = importlib.import_module(MODULE_NAME)
    monkeypatch.setattr(module, "TestResult", Mock(name="TestResult"))
    yield module
    sys.modules.pop(MODULE_NAME, None)


@pytest.fixture
def messages(monkeypatch: pytest.MonkeyPatch) -> List[str]:
    """Capture the log messages instead of writing them to a file."""
    written: List[str] = []
    monkeypatch.setattr(log, "log", written.append)
    return written


def make_sim(is_dead: bool = False, is_ghost: bool = False) -> SimpleNamespace:
    """Build a fake Sim with the given life state."""
    return SimpleNamespace(sim_info=SimpleNamespace(is_dead=is_dead, is_ghost=is_ghost))


def make_context(sim: SimpleNamespace, source: str = PIE_MENU) -> SimpleNamespace:
    """Build a fake interaction context for the acting Sim."""
    return SimpleNamespace(sim=sim, source=source, SOURCE_PIE_MENU=PIE_MENU)


def run_to_end(generator: Generator[Any, Any, Any]) -> Any:
    """Exhaust a generator and return its result."""
    try:
        while True:
            next(generator)
    except StopIteration as stop:
        return stop.value


def test_offered_option_also_runs_the_base_tests(death_interaction: ModuleType) -> None:
    """When a living Sim targets itself from the pie menu, the game's own tests run and their result is returned."""
    sim = make_sim()

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim), skip_safe_tests=False)

    assert result == "base test result ['skip_safe_tests']"


@pytest.mark.parametrize(
    "sim, source, targets_itself",
    [
        (make_sim(), PIE_MENU, False),
        (make_sim(), "autonomy", True),
        (make_sim(is_dead=True), PIE_MENU, True),
        (make_sim(is_ghost=True), PIE_MENU, True),
    ],
    ids=["another_sim", "autonomy", "dead", "ghost"],
)
def test_hidden_option_fails_without_tooltip(
    death_interaction: ModuleType, sim: SimpleNamespace, source: str, targets_itself: bool
) -> None:
    """When the target is another Sim, the request is autonomous, or the Sim is dead or a ghost, it fails without a tooltip."""
    target = sim if targets_itself else make_sim()

    result = death_interaction.DeathMenuInteraction._test(target, make_context(sim, source))

    assert result is death_interaction.TestResult.return_value
    arguments, keyword_arguments = death_interaction.TestResult.call_args
    assert arguments[0] is False
    assert "tooltip" not in keyword_arguments


def test_unreadable_sim_hides_the_option_and_is_logged(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the Sim has no sim_info, the option is hidden and the error is logged."""
    sim_without_info = SimpleNamespace()

    result = death_interaction.DeathMenuInteraction._test(sim_without_info, make_context(sim_without_info))

    assert result is death_interaction.TestResult.return_value
    assert "AttributeError" in messages[0]


def test_picked_option_is_logged_with_the_sim(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the option is picked, the log names it and the Sim, and the game's run step still runs."""
    interaction = death_interaction.DeathMenuInteraction()
    interaction.target = make_sim()

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    assert messages == ["Menu option test picked by {!r}".format(interaction.target.sim_info)]


def test_logging_failure_does_not_stop_the_interaction(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the Sim cannot be read while running, the error is logged and the game's run step still runs."""
    interaction = death_interaction.DeathMenuInteraction()
    interaction.target = None

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    assert "AttributeError" in messages[0]
