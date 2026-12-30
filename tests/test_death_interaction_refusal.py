import json
from pathlib import Path
from types import ModuleType
from typing import List
from unittest.mock import Mock

import pytest

from death_menu import death_catalog
from death_menu import death_manager
from death_menu import localization
from interaction_fakes import make_context, make_entry, make_sim


STRINGS = Path(__file__).resolve().parents[1] / "package" / "strings" / "en-us.json"


@pytest.fixture
def refusal(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Make the game refuse every death, and build localized texts that show their key."""
    game_refusal_reason = Mock(return_value="Death is disabled.")
    monkeypatch.setattr(death_manager, "game_refusal_reason", game_refusal_reason)
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))
    return game_refusal_reason


def test_death_the_game_refuses_is_disabled_and_logged(
    death_interaction: ModuleType, refusal: Mock, messages: List[str]
) -> None:
    """When the game refuses the death, the option fails with the generic tooltip and the game's reason is logged."""
    sim = make_sim()

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry(native_interaction_id=123))

    assert result is death_interaction.TestResult.return_value
    arguments, keyword_arguments = death_interaction.TestResult.call_args
    assert arguments[0] is False
    assert keyword_arguments["tooltip"]() == "localized 0x25e27fd4"
    refusal.assert_called_once_with(sim, 123, None)
    assert messages == ["Death 'fire' disabled, the game refuses it: Death is disabled."]


def test_game_is_asked_about_the_variant_and_the_object_that_would_be_used(
    death_interaction: ModuleType, refusal: Mock, messages: List[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the death has an object and the Sim's situation calls for another interaction, the game is asked about both."""
    sim = make_sim()
    found = Mock(name="object")
    monkeypatch.setattr(death_interaction.death_targets, "find_target", Mock(return_value=found))
    monkeypatch.setattr(death_interaction.death_variants, "interaction_id_for", Mock(return_value=456))
    entry = make_entry(target=death_catalog.DeathTarget(frozenset({1}), 0x2))

    death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=entry)

    refusal.assert_called_once_with(sim, 456, found)


def test_unmet_condition_wins_over_the_refusal_of_the_game(
    death_interaction: ModuleType, refusal: Mock, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When a condition of the mod is unmet, its tooltip is shown and the game is not asked."""
    sim = make_sim()
    monkeypatch.setattr(death_interaction.death_conditions, "unmet_tooltip_key", Mock(return_value=0x1234))

    death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry())

    assert death_interaction.TestResult.call_args[1]["tooltip"]() == "localized 0x1234"
    refusal.assert_not_called()


def test_hidden_option_does_not_ask_the_game(death_interaction: ModuleType, refusal: Mock) -> None:
    """When the Sim is dead, the option is hidden and the game is not asked."""
    sim = make_sim(is_dead=True)

    death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry())

    assert "tooltip" not in death_interaction.TestResult.call_args[1]
    refusal.assert_not_called()


def test_error_while_preparing_the_question_keeps_the_option(
    death_interaction: ModuleType, refusal: Mock, messages: List[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the interaction to ask about cannot be worked out, the error is logged and the option stays enabled."""
    sim = make_sim()
    monkeypatch.setattr(death_interaction.death_variants, "interaction_id_for", Mock(side_effect=RuntimeError("no variant")))

    result = death_interaction.DeathMenuInteraction._test(sim, make_context(sim), entry=make_entry())

    assert result == "base test result ['entry']"
    assert "RuntimeError: no variant" in messages[0]


def test_refusal_tooltip_has_an_english_text(death_interaction: ModuleType) -> None:
    """When the string table is read, the key of the generic tooltip has a non-empty English text."""
    texts = {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}

    assert texts[death_interaction.GAME_REFUSES_TOOLTIP_KEY].strip()
