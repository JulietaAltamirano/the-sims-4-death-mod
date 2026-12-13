from types import SimpleNamespace
from typing import Any, Callable, Dict, List
from unittest.mock import Mock

import pytest
import services
import sims4.resources

from death_menu import interaction_registry
from death_menu import log


# Class responsibility: Stand in for one of the game's tuning managers.
class FakeManager:
    def __init__(self, manager_type: Any, tuning: Dict[int, Any]) -> None:
        self.TYPE = manager_type
        self.tuning = tuning
        self.callbacks: List[Callable] = []

    def add_on_load_complete(self, callback: Callable) -> None:
        self.callbacks.append(callback)

    def get(self, instance_id: int) -> Any:
        return self.tuning.get(instance_id)

    def finish_loading(self) -> None:
        for callback in self.callbacks:
            callback(self)


@pytest.fixture
def game(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    types = sims4.resources.Types
    sim_tuning = SimpleNamespace(_super_affordances=("existing",))
    interaction = object()
    objects = FakeManager(types.OBJECT, {interaction_registry.SIM_TUNING_ID: sim_tuning})
    interactions = FakeManager(types.INTERACTION, {interaction_registry.INTERACTION_ID: interaction})
    categories = FakeManager(types.PIE_MENU_CATEGORY, {interaction_registry.ROOT_CATEGORY_ID: object()})
    managers = {manager.TYPE: manager for manager in (objects, interactions, categories)}
    messages: List[str] = []

    monkeypatch.setattr(services, "get_instance_manager", managers.__getitem__)
    monkeypatch.setattr(log, "log", messages.append)
    monkeypatch.setattr(interaction_registry, "_loaded_manager_types", set())
    interaction_registry.register_load_callbacks()

    return SimpleNamespace(
        objects=objects, interactions=interactions, categories=categories,
        sim_tuning=sim_tuning, interaction=interaction, messages=messages,
    )


def load_all(game: SimpleNamespace) -> None:
    game.objects.finish_loading()
    game.interactions.finish_loading()


@pytest.mark.parametrize("first, second", [("objects", "interactions"), ("interactions", "objects")])
def test_menu_is_added_only_after_both_managers_load(game: SimpleNamespace, first: str, second: str) -> None:
    getattr(game, first).finish_loading()
    assert game.sim_tuning._super_affordances == ("existing",)

    getattr(game, second).finish_loading()
    assert game.sim_tuning._super_affordances == ("existing", game.interaction)


def test_menu_is_not_added_twice(game: SimpleNamespace) -> None:
    load_all(game)
    load_all(game)

    assert game.sim_tuning._super_affordances == ("existing", game.interaction)
    assert game.messages == ["Death menu added to Sims."]


@pytest.mark.parametrize(
    "manager_name, description",
    [
        ("objects", "the Sim tuning"),
        ("interactions", "the interaction of DeathMenu.package"),
        ("categories", "the menu category of DeathMenu.package"),
    ],
)
def test_missing_tuning_is_logged_and_nothing_is_added(game: SimpleNamespace, manager_name: str, description: str) -> None:
    getattr(game, manager_name).tuning.clear()

    load_all(game)

    assert game.sim_tuning._super_affordances == ("existing",)
    assert len(game.messages) == 1
    assert description in game.messages[0]


def test_error_while_adding_the_menu_is_logged_and_not_raised(game: SimpleNamespace) -> None:
    game.categories.get = Mock(side_effect=RuntimeError("tuning is broken"))

    load_all(game)

    assert "RuntimeError: tuning is broken" in game.messages[-1]
    assert game.sim_tuning._super_affordances == ("existing",)
