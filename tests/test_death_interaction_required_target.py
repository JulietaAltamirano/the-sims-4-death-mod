"""Tests of the death interaction with a death whose object is required."""

from types import ModuleType
from typing import List
from unittest.mock import Mock

import pytest

from death_menu import death_catalog
from death_menu import death_manager
from death_menu import localization
from interaction_fakes import make_context, make_entry, make_interaction, make_sim, run_to_end


REQUIRED_TARGET = death_catalog.DeathTarget(frozenset({1}), 0x2, is_required=True)


@pytest.mark.parametrize(
    "object_key, condition_key, tooltip",
    [(0x2, 0x3, "localized 0x2"), (None, 0x3, "localized 0x3")],
    ids=["object_before_condition", "condition_with_the_object"],
)
def test_required_object_is_checked_before_the_conditions(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, object_key: int, condition_key: int, tooltip: str
) -> None:
    """When the required object is unmet, the option is disabled with its tooltip; with it met, with the condition's one."""
    sim = make_sim()
    monkeypatch.setattr(death_interaction.death_targets, "unmet_requirement_key", Mock(return_value=object_key))
    monkeypatch.setattr(death_interaction.death_conditions, "unmet_tooltip_key", Mock(return_value=condition_key))
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))

    death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry(target=REQUIRED_TARGET))

    arguments, keyword_arguments = death_interaction.TestResult.call_args
    assert arguments[0] is False
    assert keyword_arguments["tooltip"]() == tooltip


def test_option_with_its_required_object_runs_the_base_tests(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the required object can be used and no condition is unmet, the game's own tests run."""
    sim = make_sim()
    monkeypatch.setattr(death_interaction.death_targets, "unmet_requirement_key", Mock(return_value=None))

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry(target=REQUIRED_TARGET))

    assert result == "base test result ['entry']"


def test_option_with_a_required_object_has_no_tooltip_of_its_own(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the object of an option is required, its tooltip is left to the test that disables it."""
    find_target = Mock(return_value=None)
    monkeypatch.setattr(death_interaction.death_targets, "find_target", find_target)

    result = death_interaction.DeathMenuInteraction.get_display_tooltip(
        context=make_context(make_sim()), entry=make_entry(target=REQUIRED_TARGET)
    )

    assert result is None
    find_target.assert_not_called()


def test_death_whose_required_object_is_gone_is_not_pushed(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When the required object is gone as the option is picked, no death is requested and the log says why."""
    request_death = Mock()
    monkeypatch.setattr(death_manager, "request_death", request_death)
    monkeypatch.setattr(death_interaction.death_targets, "find_target", Mock(return_value=None))
    interaction = make_interaction(death_interaction, make_entry(target=REQUIRED_TARGET))

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    request_death.assert_not_called()
    assert messages == ["Death 'fire' not pushed: there is no usable object."]
