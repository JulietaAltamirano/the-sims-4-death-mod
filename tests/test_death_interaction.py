import importlib
from types import ModuleType, SimpleNamespace
from typing import List
from unittest.mock import Mock

import pytest

from death_menu import death_catalog
from death_menu import death_manager
from death_menu import localization
from interaction_fakes import PIE_MENU, make_context, make_entry, make_interaction, make_sim, run_to_end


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
        (make_sim(is_death_disabled=True), PIE_MENU, True),
        (make_sim(has_buff=True), PIE_MENU, True),
    ],
    ids=["another_sim", "dead", "ghost", "death_disabled", "no_deaths_buff"],
)
def test_hidden_option_fails_without_tooltip(
    death_interaction: ModuleType, sim: SimpleNamespace, source: str, targets_itself: bool
) -> None:
    """When the target is another Sim, or the Sim is dead, a ghost, not allowed to die or in an eviction, it fails without a tooltip."""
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


def test_picked_entry_requests_its_native_death_for_the_sim(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When an entry is picked, its native death is requested for the targeted Sim and the run step still runs."""
    request_death = Mock(return_value=True)
    monkeypatch.setattr(death_manager, "request_death", request_death)
    interaction = make_interaction(death_interaction, make_entry(native_interaction_id=123))

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    request_death.assert_called_once_with(interaction.target, 123, None)


def test_picked_entry_requests_the_interaction_its_situation_needs(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the Sim's situation calls for another interaction, that one is requested instead of the entry's own."""
    request_death = Mock(return_value=True)
    interaction_id_for = Mock(return_value=456)
    monkeypatch.setattr(death_manager, "request_death", request_death)
    monkeypatch.setattr(death_interaction.death_variants, "interaction_id_for", interaction_id_for)
    interaction = make_interaction(death_interaction, make_entry(native_interaction_id=123))

    run_to_end(interaction._run_interaction_gen(None))

    interaction_id_for.assert_called_once_with(interaction.target, interaction.entry, None)
    request_death.assert_called_once_with(interaction.target, 456, None)


@pytest.mark.parametrize("found", [Mock(name="object"), None], ids=["usable", "gone_after_the_menu_opened"])
def test_picked_entry_with_a_target_is_pushed_on_the_object_found_then(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, found: object
) -> None:
    """When an entry with a target is picked, the object is searched again and it, or None if it is gone, is pushed."""
    request_death = Mock(return_value=True)
    find_target = Mock(return_value=found)
    monkeypatch.setattr(death_manager, "request_death", request_death)
    monkeypatch.setattr(death_interaction.death_targets, "find_target", find_target)
    target = death_catalog.DeathTarget(frozenset({1}), 0x2)
    interaction = make_interaction(death_interaction, make_entry(native_interaction_id=123, target=target))

    run_to_end(interaction._run_interaction_gen(None))

    find_target.assert_called_once_with(interaction.target, target)
    request_death.assert_called_once_with(interaction.target, 123, found)


def test_logging_failure_does_not_stop_the_interaction(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the Sim cannot be read while running, the error is logged and the game's run step still runs."""
    interaction = make_interaction(death_interaction, make_entry())
    interaction.target = None

    result = run_to_end(interaction._run_interaction_gen(None))

    assert result == "base run result"
    assert "AttributeError" in messages[0]


def test_unmet_condition_disables_the_option_with_its_tooltip(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the entry's condition does not hold, the option fails with a tooltip that builds the text of that condition."""
    sim = make_sim()
    entry = make_entry(conditions=(death_catalog.OUTDOORS,))
    unmet_tooltip_key = Mock(return_value=0x1234)
    monkeypatch.setattr(death_interaction.death_conditions, "unmet_tooltip_key", unmet_tooltip_key)
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=entry)

    assert result is death_interaction.TestResult.return_value
    arguments, keyword_arguments = death_interaction.TestResult.call_args
    assert arguments[0] is False
    assert keyword_arguments["tooltip"]("actor", target="target") == "localized 0x1234"
    unmet_tooltip_key.assert_called_once_with(sim, entry.conditions)


@pytest.mark.parametrize("conditions", [(), (death_catalog.OUTDOORS,)], ids=["no_condition", "met_condition"])
def test_option_with_nothing_unmet_runs_the_base_tests(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, conditions: tuple
) -> None:
    """When the entry needs no condition, or its condition holds, the game's own tests run and their result is returned."""
    sim = make_sim()
    monkeypatch.setattr(death_interaction.death_conditions, "unmet_tooltip_key", Mock(return_value=None))

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry(conditions=conditions))

    assert result == "base test result ['entry']"


def test_hidden_menu_is_not_shown_disabled_by_a_condition(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the Sim is dead and the entry's condition does not hold, it fails without a tooltip and no condition is checked."""
    sim = make_sim(is_dead=True)
    unmet_tooltip_key = Mock(return_value=0x1234)
    monkeypatch.setattr(death_interaction.death_conditions, "unmet_tooltip_key", unmet_tooltip_key)

    death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry(conditions=(death_catalog.OUTDOORS,)))

    assert "tooltip" not in death_interaction.TestResult.call_args[1]
    unmet_tooltip_key.assert_not_called()


@pytest.mark.parametrize(
    "found, tooltip", [(None, "localized 0x2"), (Mock(name="object"), None)], ids=["no_usable_object", "usable_object"]
)
def test_tooltip_of_an_enabled_option_says_what_to_place_without_an_object(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, found: object, tooltip: str
) -> None:
    """When the death of an option has no usable object, its tooltip is the text of the target; with one, there is none."""
    sim = make_sim()
    find_target = Mock(return_value=found)
    monkeypatch.setattr(death_interaction.death_targets, "find_target", find_target)
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))
    target = death_catalog.DeathTarget(frozenset({1}), 0x2)

    result = death_interaction.DeathMenuInteraction.get_display_tooltip(
        context=make_context(sim), target=sim, entry=make_entry(target=target)
    )

    assert result == tooltip
    find_target.assert_called_once_with(sim, target)


def test_option_without_a_target_has_no_tooltip(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the death of an option needs no object, there is no tooltip and no object is searched."""
    find_target = Mock()
    monkeypatch.setattr(death_interaction.death_targets, "find_target", find_target)

    result = death_interaction.DeathMenuInteraction.get_display_tooltip(context=make_context(make_sim()), entry=make_entry())

    assert result is None
    find_target.assert_not_called()


def test_tooltip_that_raises_is_left_out_and_logged(death_interaction: ModuleType, messages: List[str]) -> None:
    """When the tooltip cannot be worked out, there is none and the error is logged."""
    result = death_interaction.DeathMenuInteraction.get_display_tooltip(context=make_context(make_sim()))

    assert result is None
    assert "AttributeError" in messages[0]
