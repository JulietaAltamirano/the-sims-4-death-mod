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

from death_menu import death_catalog
from death_menu import death_manager
from death_menu import localization
from death_menu import log
from death_menu import menu_categories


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


def make_sim(is_dead: bool = False, is_ghost: bool = False, age_name: str = "ADULT") -> SimpleNamespace:
    """Build a fake Sim with the given life state and the name of its age."""
    age = SimpleNamespace(name=age_name)
    return SimpleNamespace(sim_info=SimpleNamespace(is_dead=is_dead, is_ghost=is_ghost, age=age))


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


def make_entry(death_id: str = "fire", native_interaction_id: int = 123, ages: Any = ("ADULT",)) -> death_catalog.DeathEntry:
    """Build a catalog entry for an Accidents death that allows the given ages."""
    return death_catalog.DeathEntry(
        death_id, 0x1, menu_categories.ACCIDENTS, native_interaction_id, frozenset(ages)
    )


def make_interaction(death_interaction: ModuleType, entry: death_catalog.DeathEntry) -> Any:
    """Create the interaction for a catalog entry, acting on a fake Sim."""
    interaction = death_interaction.DeathMenuInteraction(None, None, entry=entry)
    interaction.target = make_sim()
    return interaction


def test_picked_entry_requests_its_native_death_for_the_sim(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When an entry is picked, its native death is requested for the targeted Sim and the run step still runs."""
    request_death = Mock(return_value=True)
    monkeypatch.setattr(death_manager, "request_death", request_death)
    interaction = make_interaction(death_interaction, make_entry(native_interaction_id=123))

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    request_death.assert_called_once_with(interaction.target, 123)


def test_logging_failure_does_not_stop_the_interaction(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the Sim cannot be read while running, the error is logged and the game's run step still runs."""
    interaction = make_interaction(death_interaction, make_entry())
    interaction.target = None

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    assert "AttributeError" in messages[0]


def test_one_menu_item_is_offered_per_entry_the_age_allows(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When an adult's potential interactions are requested, there is one pair per adult entry, each carrying its entry."""
    adult_entries = (make_entry("fire"), make_entry("drowning", 456, ("CHILD", "ADULT")))
    child_entry = make_entry("child_only", 789, ("CHILD",))
    monkeypatch.setattr(death_catalog, "_active_catalog", (adult_entries[0], child_entry, adult_entries[1]))
    interaction_class = death_interaction.DeathMenuInteraction
    sim = make_sim(age_name="ADULT")

    pairs = list(interaction_class.potential_interactions(sim, "context", extra="value"))

    assert pairs == [death_interaction.AffordanceObjectPair.return_value] * 2
    calls = death_interaction.AffordanceObjectPair.call_args_list
    assert [call[1]["entry"] for call in calls] == list(adult_entries)
    assert all(call[0] == (interaction_class, sim, interaction_class, None) for call in calls)
    assert all(call[1]["extra"] == "value" for call in calls)


def test_no_menu_item_is_offered_to_a_sim_that_pregnancy_blocks(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When pregnancy blocks deaths on an adult Sim, no menu item is offered for entries it blocks."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(),))
    monkeypatch.setattr(death_interaction.pregnancy_restrictions, "pregnancy_blocks_death", lambda _: True)

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(), "context")) == []


def test_no_menu_item_is_offered_to_a_toddler(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When no entry allows the toddler age, a toddler is offered no menu item, so "Death..." is not shown."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(ages=("CHILD", "ADULT")),))

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(age_name="TODDLER"), "context")) == []


def test_unreadable_age_offers_no_menu_item_and_is_logged(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When the target's age cannot be read, no menu item is offered and the error is logged."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(),))
    sim_without_age = SimpleNamespace(sim_info=SimpleNamespace())

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(sim_without_age, "context")) == []
    assert "AttributeError" in messages[0]


def test_no_menu_item_is_offered_before_the_catalog_is_loaded(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the catalog has not been loaded, no menu item is offered."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(), "context")) == []


def test_name_is_the_localized_text_of_the_entry(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the name is requested from the class or from an item, it is the localized string of the entry's name key."""
    entry = make_entry()
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))
    interaction = make_interaction(death_interaction, entry)

    from_parameters = death_interaction.DeathMenuInteraction._get_name(entry=entry)

    assert from_parameters == interaction._get_name() == "localized {:#x}".format(entry.name_key_id)


def test_category_is_the_loaded_tuning_of_the_entry_category(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the category is requested from the class or from an item, it is the loaded tuning of the entry's category."""
    entry = make_entry()
    category_tuning = object()
    category_id = menu_categories.CATEGORY_IDS[entry.category]
    manager = SimpleNamespace(types={("category", category_id): category_tuning, ("category", 1): object()})
    monkeypatch.setattr(services, "get_instance_manager", lambda manager_type: manager)
    monkeypatch.setattr(sims4.resources, "get_resource_key", lambda instance_id, manager_type: ("category", instance_id))
    interaction = make_interaction(death_interaction, entry)

    from_parameters = death_interaction.DeathMenuInteraction.get_pie_menu_category(entry=entry)

    assert from_parameters is interaction.get_pie_menu_category() is category_tuning
