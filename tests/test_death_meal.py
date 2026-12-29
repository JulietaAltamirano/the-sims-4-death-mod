from types import SimpleNamespace
from typing import Any, List
from unittest.mock import Mock

import pytest

from death_menu import death_catalog
from death_menu import death_meal


DISH_ID = 100
COMMODITY_ID = 200
MEAL = death_catalog.DeathMeal(frozenset({DISH_ID}), COMMODITY_ID, 0x1)


def make_interaction(interaction_id: int, dish_id: int) -> SimpleNamespace:
    """Build a running interaction with the given id, on an object with the given tuning id."""
    return SimpleNamespace(affordance=SimpleNamespace(guid64=interaction_id), target=SimpleNamespace(guid64=dish_id))


@pytest.mark.parametrize(
    "running, expected",
    [
        ([make_interaction(death_meal.CONSUME_FOOD_ID, DISH_ID)], True),
        ([make_interaction(1, 2), make_interaction(death_meal.CONSUME_FOOD_ID, DISH_ID)], True),
        ([make_interaction(death_meal.CONSUME_FOOD_ID, 999)], False),
        ([make_interaction(1, DISH_ID)], False),
        ([], False),
    ],
    ids=["eating_the_dish", "among_others", "eating_something_else", "doing_something_else_with_the_dish", "not_eating"],
)
def test_eating_the_dish(running: List[Any], expected: bool) -> None:
    """When the Sim runs the eating interaction on the dish it is eating it, and otherwise it is not."""
    assert death_meal.is_eating(SimpleNamespace(si_state=running), MEAL) is expected


def test_queued_dish_does_not_count() -> None:
    """When the meal is only queued, so it is not among the running interactions, the Sim is not eating it."""
    sim = SimpleNamespace(si_state=[], queue=[make_interaction(death_meal.CONSUME_FOOD_ID, DISH_ID)])

    assert not death_meal.is_eating(sim, MEAL)


def test_unreadable_interactions_count_as_not_eating(messages: List[str]) -> None:
    """When the Sim's interactions cannot be read, it is not eating the dish and the error is logged."""
    assert not death_meal.is_eating(SimpleNamespace(), MEAL)
    assert "AttributeError" in messages[0]


def test_meal_is_made_deadly_through_its_commodity(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When the commodity is loaded, it is added to the Sim at its deadly value."""
    sim = Mock()
    monkeypatch.setattr(death_meal.tuning_lookup, "loaded_tuning", lambda _, tuning_id: tuning_id)

    assert death_meal.make_deadly(sim, MEAL)
    sim.commodity_tracker.set_value.assert_called_once_with(COMMODITY_ID, -1, add=True)


def test_meal_without_its_commodity_is_left_alone(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When the commodity is not loaded, nothing is set on the Sim and the log says why."""
    sim = Mock()
    monkeypatch.setattr(death_meal.tuning_lookup, "loaded_tuning", lambda *_: None)

    assert not death_meal.make_deadly(sim, MEAL)
    sim.commodity_tracker.set_value.assert_not_called()
    assert messages == ["Meal not made deadly: the commodity 200 is not loaded."]


def test_error_making_the_meal_deadly_is_logged(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When setting the commodity fails, the error is logged and reported as not done."""
    sim = Mock()
    sim.commodity_tracker.set_value.side_effect = RuntimeError("broken")
    monkeypatch.setattr(death_meal.tuning_lookup, "loaded_tuning", lambda _, tuning_id: tuning_id)

    assert not death_meal.make_deadly(sim, MEAL)
    assert "broken" in messages[0]
