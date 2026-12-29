"""Tests of the death interaction with a death that a meal causes."""

import dataclasses
from types import ModuleType
from unittest.mock import Mock

import pytest

from death_menu import death_catalog
from death_menu import death_manager
from death_menu import localization
from interaction_fakes import make_context, make_entry, make_interaction, make_sim, run_to_end


MEAL = death_catalog.DeathMeal(frozenset({1}), 2, 0x3)
ENTRY = dataclasses.replace(make_entry(), meal=MEAL)


@pytest.mark.parametrize(
    "is_eating, expected", [(True, None), (False, "localized 0x3")], ids=["eating_the_dish", "not_eating_it"]
)
def test_tooltip_of_a_death_by_a_meal(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, is_eating: bool, expected: str
) -> None:
    """When the Sim is not eating the dish the option says so, and when it is the option has no tooltip."""
    monkeypatch.setattr(death_interaction.death_meal, "is_eating", Mock(return_value=is_eating))
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))

    result = death_interaction.DeathMenuInteraction.get_display_tooltip(context=make_context(make_sim()), entry=ENTRY)

    assert result == expected


def test_death_of_a_sim_eating_the_dish_goes_through_the_meal(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the Sim is eating the dish, the meal is made deadly and no death interaction is pushed."""
    request_death, make_deadly = Mock(), Mock()
    monkeypatch.setattr(death_manager, "request_death", request_death)
    monkeypatch.setattr(death_interaction.death_meal, "is_eating", Mock(return_value=True))
    monkeypatch.setattr(death_interaction.death_meal, "make_deadly", make_deadly)
    interaction = make_interaction(death_interaction, ENTRY)

    run_to_end(interaction._run_interaction_gen(None))

    make_deadly.assert_called_once_with(interaction.target, MEAL)
    request_death.assert_not_called()


def test_death_of_a_sim_not_eating_the_dish_is_pushed_without_object(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the Sim is not eating the dish, the entry's interaction is pushed without an object."""
    request_death, make_deadly = Mock(), Mock()
    monkeypatch.setattr(death_manager, "request_death", request_death)
    monkeypatch.setattr(death_interaction.death_meal, "is_eating", Mock(return_value=False))
    monkeypatch.setattr(death_interaction.death_meal, "make_deadly", make_deadly)
    interaction = make_interaction(death_interaction, ENTRY)

    run_to_end(interaction._run_interaction_gen(None))

    request_death.assert_called_once_with(interaction.target, ENTRY.native_interaction_id, None)
    make_deadly.assert_not_called()
