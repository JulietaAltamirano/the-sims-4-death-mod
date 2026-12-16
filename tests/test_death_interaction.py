import functools
import importlib
import sys
from types import ModuleType, SimpleNamespace
from typing import Any, Callable, Generator, Iterator, List
from unittest.mock import Mock

import pytest
import services
import sims4.resources
import sims4.utils

from death_menu import death_manager
from death_menu import localization
from death_menu import log
from death_menu import menu_categories
from death_menu import menu_options


MODULE_NAME = "death_menu.death_interaction"
PIE_MENU = "pie_menu"


# Class responsibility: Stand in for the game's flexmethod, which passes the class and the instance, or None, to a method.
class FakeFlexMethod:
    def __init__(self, function: Callable) -> None:
        """Keep the method to bind."""
        self.function = function

    def __get__(self, instance: Any, owner: type) -> Callable:
        """Bind the method to the class and to the instance, which is None when read from the class."""
        return functools.partial(self.function, owner, instance)


# Class responsibility: Stand in for the game's ImmediateSuperInteraction, which tests cannot import.
class FakeImmediateSuperInteraction:
    def __init__(self, aop: Any, context: Any, **kwargs: Any) -> None:
        """Accept the arguments the game passes when it creates an interaction."""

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
    """Import the module under test with a fake base class and flexmethod, and mocks for TestResult and the pairs."""
    # Subclassing a mock yields a mock, and so does decorating with one, so both must be real before the import.
    base_module = importlib.import_module("interactions.base.immediate_interaction")
    monkeypatch.setattr(base_module, "ImmediateSuperInteraction", FakeImmediateSuperInteraction)
    monkeypatch.setattr(sims4.utils, "flexmethod", FakeFlexMethod)
    sys.modules.pop(MODULE_NAME, None)
    module = importlib.import_module(MODULE_NAME)
    monkeypatch.setattr(module, "TestResult", Mock(name="TestResult"))
    monkeypatch.setattr(module, "AffordanceObjectPair", Mock(name="AffordanceObjectPair"))
    # The default mock would report a death interaction, so every Sim would look like it is dying.
    monkeypatch.setattr(death_manager, "get_death_interaction", Mock(return_value=None))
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
        (make_sim(is_dead=True), PIE_MENU, True),
        (make_sim(is_ghost=True), PIE_MENU, True),
    ],
    ids=["another_sim", "dead", "ghost"],
)
def test_hidden_option_fails_without_tooltip(
    death_interaction: ModuleType, sim: SimpleNamespace, source: str, targets_itself: bool
) -> None:
    """When the target is another Sim, or the Sim is dead or a ghost, it fails without a tooltip."""
    target = sim if targets_itself else make_sim()

    result = death_interaction.DeathMenuInteraction._test(target, make_context(sim, source))

    assert result is death_interaction.TestResult.return_value
    arguments, keyword_arguments = death_interaction.TestResult.call_args
    assert arguments[0] is False
    assert "tooltip" not in keyword_arguments


def test_option_on_a_dying_sim_is_hidden(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the Sim targeting itself already has a death interaction, the option fails without a tooltip."""
    sim = make_sim()
    is_dying = Mock(return_value=True)
    monkeypatch.setattr(death_manager, "is_dying", is_dying)

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim))

    assert result is death_interaction.TestResult.return_value
    arguments, keyword_arguments = death_interaction.TestResult.call_args
    assert arguments[0] is False
    assert "tooltip" not in keyword_arguments
    is_dying.assert_called_once_with(sim)


def test_interaction_inherits_the_game_lock_on_autonomous_use(death_interaction: ModuleType) -> None:
    """When the interaction class is inspected, it extends the game's immediate super interaction, which forbids autonomy."""
    base_module = importlib.import_module("interactions.base.immediate_interaction")

    assert issubclass(death_interaction.DeathMenuInteraction, base_module.ImmediateSuperInteraction)


@pytest.mark.parametrize(
    "source",
    ["autonomy", "script", "script_with_user_intent", "reaction", "social_adjustment"],
)
def test_request_that_does_not_come_from_the_pie_menu_is_hidden(death_interaction: ModuleType, source: str) -> None:
    """When a living Sim targets itself from any source other than the pie menu, the option fails without a tooltip."""
    sim = make_sim()

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim, source))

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


def make_interaction(death_interaction: ModuleType, option: menu_options.MenuOption) -> Any:
    """Create the interaction for an option, acting on a fake Sim."""
    interaction = death_interaction.DeathMenuInteraction(None, None, option=option)
    interaction.target = make_sim()
    return interaction


def test_picked_option_is_logged_with_the_sim(
    death_interaction: ModuleType, messages: List[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """When an option without a native death is picked, the log names it and the Sim, and no death is requested."""
    request_death = Mock()
    monkeypatch.setattr(death_manager, "request_death", request_death)
    option = menu_options.MENU_OPTIONS[1]
    interaction = make_interaction(death_interaction, option)

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    assert messages == ["Menu option {} picked by {!r}".format(option.option_id, interaction.target.sim_info)]
    request_death.assert_not_called()


def test_option_with_a_native_death_requests_it_for_the_sim(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When an option with a native death is picked, it is requested for the targeted Sim and the run step still runs."""
    request_death = Mock(return_value=True)
    monkeypatch.setattr(death_manager, "request_death", request_death)
    option = menu_options.MenuOption("native", 0x1, menu_categories.ACCIDENTS, native_interaction_id=123)
    interaction = make_interaction(death_interaction, option)

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    request_death.assert_called_once_with(interaction.target, 123)


def test_logging_failure_does_not_stop_the_interaction(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the Sim cannot be read while running, the error is logged and the game's run step still runs."""
    interaction = make_interaction(death_interaction, menu_options.MENU_OPTIONS[0])
    interaction.target = None

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    assert "AttributeError" in messages[0]


def test_one_menu_item_is_offered_per_option(death_interaction: ModuleType) -> None:
    """When the potential interactions are requested, there is one pair per option, each carrying its option."""
    interaction_class = death_interaction.DeathMenuInteraction

    pairs = list(interaction_class.potential_interactions("sim", "context", extra="value"))

    assert pairs == [death_interaction.AffordanceObjectPair.return_value] * len(menu_options.MENU_OPTIONS)
    calls = death_interaction.AffordanceObjectPair.call_args_list
    assert [call[1]["option"] for call in calls] == list(menu_options.MENU_OPTIONS)
    assert all(call[0] == (interaction_class, "sim", interaction_class, None) for call in calls)
    assert all(call[1]["extra"] == "value" for call in calls)


def test_name_is_the_localized_text_of_the_option(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the name is requested from the class or from an item, it is the localized string of the option's name key."""
    option = menu_options.MENU_OPTIONS[2]
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))
    interaction = make_interaction(death_interaction, option)

    from_parameters = death_interaction.DeathMenuInteraction._get_name(option=option)

    assert from_parameters == interaction._get_name() == "localized {:#x}".format(option.name_key_id)


def test_category_is_the_loaded_tuning_of_the_option_category(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the category is requested from the class or from an item, it is the loaded tuning of the option's category."""
    option = menu_options.MENU_OPTIONS[3]
    category_tuning = object()
    category_id = menu_categories.CATEGORY_IDS[option.category]
    manager = SimpleNamespace(types={("category", category_id): category_tuning, ("category", 1): object()})
    monkeypatch.setattr(services, "get_instance_manager", lambda manager_type: manager)
    monkeypatch.setattr(sims4.resources, "get_resource_key", lambda instance_id, manager_type: ("category", instance_id))
    interaction = make_interaction(death_interaction, option)

    from_parameters = death_interaction.DeathMenuInteraction.get_pie_menu_category(option=option)

    assert from_parameters is interaction.get_pie_menu_category() is category_tuning
