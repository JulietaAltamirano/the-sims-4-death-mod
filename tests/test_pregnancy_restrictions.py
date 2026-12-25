from typing import List
from unittest.mock import MagicMock

import pytest

from death_menu import log
from death_menu import menu_categories
from death_menu.pack_modules import base_game
from death_menu import pregnancy_restrictions
from death_menu.death_catalog import DeathEntry


def make_entry(death_id: str, blocked_by_pregnancy: bool) -> DeathEntry:
    """Build an adult Accidents entry with the given pregnancy rule."""
    return DeathEntry(
        death_id, hash(death_id), menu_categories.ACCIDENTS, 1, frozenset({"ADULT"}), blocked_by_pregnancy=blocked_by_pregnancy
    )


@pytest.fixture
def messages(monkeypatch: pytest.MonkeyPatch) -> List[str]:
    """Collect the messages written to the log instead of writing them to a file."""
    collected: List[str] = []
    monkeypatch.setattr(log, "log", collected.append)
    return collected


def load_test_set(monkeypatch: pytest.MonkeyPatch, test_set: object) -> None:
    """Make the game's instance manager return the given test set."""
    manager = MagicMock()
    manager.types.get.return_value = test_set
    monkeypatch.setattr(pregnancy_restrictions.services, "get_instance_manager", lambda _: manager)


def test_every_entry_is_kept_when_pregnancy_does_not_block() -> None:
    """When pregnancy does not block deaths, every entry is kept in order."""
    entries = (make_entry("blocked", True), make_entry("free", False))

    assert pregnancy_restrictions.entries_for_pregnancy(entries, False) == entries


def test_only_unblocked_entries_are_kept_when_pregnancy_blocks() -> None:
    """When pregnancy blocks deaths, only the entries it does not block are kept, in order."""
    first = make_entry("first", False)
    blocked = make_entry("blocked", True)
    last = make_entry("last", False)

    assert pregnancy_restrictions.entries_for_pregnancy([first, blocked, last], True) == (first, last)


def test_no_base_game_death_is_left_when_pregnancy_blocks() -> None:
    """When pregnancy blocks deaths, none of the base game entries is kept."""
    assert pregnancy_restrictions.entries_for_pregnancy(base_game.ENTRIES, True) == ()


@pytest.mark.parametrize("passes, blocks", ((True, False), (False, True)))
def test_pregnancy_blocks_death_when_the_test_set_fails(monkeypatch: pytest.MonkeyPatch, passes: bool, blocks: bool) -> None:
    """When the game's test set passes, pregnancy does not block; when it fails, it does."""
    test_set = MagicMock(return_value=passes)
    load_test_set(monkeypatch, test_set)
    resolver = MagicMock()
    monkeypatch.setattr(pregnancy_restrictions, "SingleSimResolver", resolver)
    sim_info = MagicMock()

    assert pregnancy_restrictions.pregnancy_blocks_death(sim_info) is blocks
    resolver.assert_called_once_with(sim_info)
    test_set.assert_called_once_with(resolver.return_value)


def test_missing_test_set_does_not_block(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When the test set is not loaded, pregnancy does not block and the problem is logged."""
    load_test_set(monkeypatch, None)

    assert pregnancy_restrictions.pregnancy_blocks_death(MagicMock()) is False
    assert "25731" in messages[0]


def test_failing_test_set_does_not_block(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When running the test set raises, pregnancy does not block and the traceback is logged."""
    load_test_set(monkeypatch, MagicMock(side_effect=RuntimeError("broken")))

    assert pregnancy_restrictions.pregnancy_blocks_death(MagicMock()) is False
    assert "broken" in messages[0]
