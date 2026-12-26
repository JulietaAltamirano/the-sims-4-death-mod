import dataclasses
from types import SimpleNamespace
from typing import Any, Callable, Dict, List
from unittest.mock import Mock

import pytest
import services
import sims4.common
import sims4.resources

from death_menu import death_catalog
from death_menu import interaction_registry
from death_menu import log
from death_menu import menu_categories
from death_menu import pack_modules
from death_menu.pack_modules import base_game


# Class responsibility: Stand in for one of the game's tuning managers.
class FakeManager:
    def __init__(self, manager_type: Any, tuning: Dict[int, Any]) -> None:
        """Store the manager type and the tuning it has loaded."""
        self.TYPE = manager_type
        self.types = {(manager_type, instance_id): value for instance_id, value in tuning.items()}
        self.callbacks: List[Callable] = []

    def add_on_load_complete(self, callback: Callable) -> None:
        """Keep the callback to run when loading finishes."""
        self.callbacks.append(callback)

    def get(self, instance_id: int) -> Any:
        """Fail as the object manager does: its get looks up catalog objects, not tuning."""
        raise TypeError("argument 1 must be int, not None")

    def finish_loading(self) -> None:
        """Run the registered callbacks, as the game does after loading."""
        for callback in self.callbacks:
            callback(self)


@pytest.fixture
def game(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Register the callbacks on fake managers that hold all the needed tuning."""
    types = sims4.resources.Types
    sim_tuning = SimpleNamespace(_super_affordances=("existing",))
    interaction = object()
    objects = FakeManager(types.OBJECT, {interaction_registry.SIM_TUNING_ID: sim_tuning})
    native = {entry.native_interaction_id: object() for entry in pack_modules.load_entries()}
    interactions = FakeManager(types.INTERACTION, {interaction_registry.INTERACTION_ID: interaction, **native})
    categories = FakeManager(types.PIE_MENU_CATEGORY, {category_id: object() for category_id in menu_categories.CATEGORY_IDS.values()})
    managers = {manager.TYPE: manager for manager in (objects, interactions, categories)}
    messages: List[str] = []

    monkeypatch.setattr(services, "get_instance_manager", managers.__getitem__)
    monkeypatch.setattr(sims4.resources, "get_resource_key", lambda instance_id, manager_type: (manager_type, instance_id))
    monkeypatch.setattr(log, "log", messages.append)
    monkeypatch.setattr(interaction_registry, "_loaded_manager_types", set())
    interaction_registry.register_load_callbacks()

    return SimpleNamespace(
        objects=objects, interactions=interactions, categories=categories,
        sim_tuning=sim_tuning, interaction=interaction, messages=messages,
    )


def load_all(game: SimpleNamespace) -> None:
    """Finish loading both managers the registry waits for."""
    game.objects.finish_loading()
    game.interactions.finish_loading()


@pytest.mark.parametrize("first, second", [("objects", "interactions"), ("interactions", "objects")])
def test_menu_is_added_only_after_both_managers_load(game: SimpleNamespace, first: str, second: str) -> None:
    """When the two managers load in either order, the menu is added only after the second one."""
    getattr(game, first).finish_loading()
    assert game.sim_tuning._super_affordances == ("existing",)

    getattr(game, second).finish_loading()
    assert game.sim_tuning._super_affordances == ("existing", game.interaction)


def test_menu_is_not_added_twice(game: SimpleNamespace) -> None:
    """When the managers finish loading twice, the menu is added and logged only once."""
    load_all(game)
    load_all(game)

    assert game.sim_tuning._super_affordances == ("existing", game.interaction)
    assert game.messages == ["Death menu added to Sims."]


@pytest.mark.parametrize(
    "manager_name, description",
    [
        ("objects", "the Sim tuning"),
        ("interactions", "the interaction of DeathMenu.package"),
    ],
)
def test_missing_tuning_is_logged_and_nothing_is_added(game: SimpleNamespace, manager_name: str, description: str) -> None:
    """When the Sim tuning, the interaction or the category is missing, the log names it and nothing is added."""
    manager = getattr(game, manager_name)
    needed = {"objects": interaction_registry.SIM_TUNING_ID, "interactions": interaction_registry.INTERACTION_ID}
    del manager.types[(manager.TYPE, needed[manager_name])]

    load_all(game)

    assert game.sim_tuning._super_affordances == ("existing",)
    assert len(game.messages) == 1
    assert description in game.messages[0]


@pytest.mark.parametrize("category", sorted(menu_categories.CATEGORY_IDS))
def test_any_missing_category_is_logged_and_nothing_is_added(game: SimpleNamespace, category: str) -> None:
    """When any one category is missing, the log names it and the menu is not added."""
    del game.categories.types[(game.categories.TYPE, menu_categories.CATEGORY_IDS[category])]

    load_all(game)

    assert game.sim_tuning._super_affordances == ("existing",)
    assert len(game.messages) == 1
    assert "the {} menu category of DeathMenu.package".format(category) in game.messages[0]


def test_every_missing_category_is_logged(game: SimpleNamespace) -> None:
    """When no category is loaded, the log names each of them, not only the first one."""
    game.categories.types.clear()

    load_all(game)

    assert len(game.messages) == len(menu_categories.CATEGORY_IDS)
    assert game.sim_tuning._super_affordances == ("existing",)


def test_error_while_adding_the_menu_is_logged_and_not_raised(game: SimpleNamespace) -> None:
    """When reading the tuning raises, the error is logged and not raised, and nothing is added."""
    game.categories.types = Mock(get=Mock(side_effect=RuntimeError("tuning is broken")))

    load_all(game)

    assert "RuntimeError: tuning is broken" in game.messages[-1]
    assert game.sim_tuning._super_affordances == ("existing",)


def test_catalog_is_loaded_before_the_menu_is_added(game: SimpleNamespace, monkeypatch: pytest.MonkeyPatch) -> None:
    """When both managers finish loading, the catalog holds the pack module entries by the time the menu is added."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())
    seen: List[Any] = []
    monkeypatch.setattr(interaction_registry, "_add_menu_to_sims", lambda: seen.append(death_catalog.active_entries()))

    load_all(game)

    assert seen == [pack_modules.load_entries()]


def test_second_load_round_keeps_one_copy_of_each_death(game: SimpleNamespace, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the managers finish loading twice, the catalog still holds each entry once."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())

    load_all(game)
    load_all(game)

    assert death_catalog.active_entries() == pack_modules.load_entries()


def test_death_with_an_interaction_that_is_not_loaded_is_dropped_and_logged(
    game: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When one native interaction is not loaded, only its death is left out, the log names it and the menu is added."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())
    missing = base_game.ENTRIES[0]
    del game.interactions.types[(game.interactions.TYPE, missing.native_interaction_id)]

    load_all(game)

    assert death_catalog.active_entries() == pack_modules.load_entries()[1:]
    assert repr(missing.death_id) in game.messages[0] and str(missing.native_interaction_id) in game.messages[0]
    assert game.sim_tuning._super_affordances == ("existing", game.interaction)


@pytest.mark.parametrize(
    "malformed",
    ["not an entry", dataclasses.replace(base_game.ENTRIES[0], death_id="bad", native_interaction_id=[])],
    ids=["not_an_entry", "unhashable_interaction_id"],
)
def test_malformed_entry_does_not_stop_the_interaction_check(
    game: SimpleNamespace, monkeypatch: pytest.MonkeyPatch, malformed: Any
) -> None:
    """When checking one entry raises, it is logged and dropped, and the other deaths and the menu are still added."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())
    monkeypatch.setattr(pack_modules, "load_entries", lambda: (malformed,) + base_game.ENTRIES)

    load_all(game)

    assert death_catalog.active_entries() == base_game.ENTRIES
    assert "Traceback" in game.messages[0]
    assert game.sim_tuning._super_affordances == ("existing", game.interaction)


def test_menu_is_added_when_a_module_fails(game: SimpleNamespace, monkeypatch: pytest.MonkeyPatch) -> None:
    """When one death module cannot be imported, the other deaths are loaded and the menu is added."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())
    monkeypatch.setattr(pack_modules, "MODULE_NAMES", ("missing_deaths", "base_game"))

    load_all(game)

    assert death_catalog.active_entries() == base_game.ENTRIES
    assert game.sim_tuning._super_affordances == ("existing", game.interaction)


def test_death_of_a_missing_pack_is_not_in_the_catalog(game: SimpleNamespace, monkeypatch: pytest.MonkeyPatch) -> None:
    """When a pack is not available, its death is not in the catalog although its interaction is loaded, and the rest are."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())
    monkeypatch.setattr(sims4.common, "Pack", SimpleNamespace(name_to_value={"EP05": 5}))
    monkeypatch.setattr(sims4.common, "is_available_pack", Mock(return_value=False))
    pack_death = dataclasses.replace(base_game.ENTRIES[0], death_id="pack_death", name_key_id=1, required_packs=("EP05",))
    monkeypatch.setattr(pack_modules, "load_entries", lambda: (pack_death,) + base_game.ENTRIES)

    load_all(game)

    assert death_catalog.active_entries() == base_game.ENTRIES
    assert "'pack_death' (missing EP05)" in game.messages[0]
