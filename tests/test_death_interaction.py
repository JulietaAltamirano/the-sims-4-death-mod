import importlib
from types import ModuleType, SimpleNamespace
from typing import List
from unittest.mock import Mock

import pytest

from death_menu import death_manager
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
