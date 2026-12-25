import dataclasses
from types import SimpleNamespace
from typing import Any, List, Tuple
from unittest.mock import Mock

import pytest
import sims4.common

from death_menu import pack_detection
from death_menu.death_catalog import DeathEntry
from death_menu.pack_modules import base_game


@pytest.fixture
def is_available_pack(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Give the game module two known packs and a check that says yes."""
    check = Mock(return_value=True)
    monkeypatch.setattr(sims4.common, "Pack", SimpleNamespace(name_to_value={"BASE_GAME": 0, "EP05": 5}))
    monkeypatch.setattr(sims4.common, "is_available_pack", check)
    return check


@pytest.mark.parametrize("available", (True, False))
def test_pack_availability_is_the_games_answer(is_available_pack: Mock, messages: List[str], available: bool) -> None:
    """When the pack is known, the game is asked about it and its answer is returned without logging."""
    is_available_pack.return_value = available

    assert pack_detection.is_pack_available("EP05") is available
    is_available_pack.assert_called_once_with(5)
    assert messages == []


def test_base_game_is_looked_up_although_its_value_is_zero(is_available_pack: Mock, messages: List[str]) -> None:
    """When the pack is the base game, whose value is 0, the game is asked about it instead of taking it as unknown."""
    assert pack_detection.is_pack_available("BASE_GAME") is True
    is_available_pack.assert_called_once_with(0)
    assert messages == []


def test_unknown_pack_is_not_available(is_available_pack: Mock, messages: List[str]) -> None:
    """When the name is not a pack of the game, it is not available, the game is not asked and the name is logged."""
    assert pack_detection.is_pack_available("EP99") is False
    is_available_pack.assert_not_called()
    assert "'EP99'" in messages[0]


def test_failing_check_is_not_available(is_available_pack: Mock, messages: List[str]) -> None:
    """When the game's check raises, the pack is not available and the traceback is logged."""
    is_available_pack.side_effect = RuntimeError("broken")

    assert pack_detection.is_pack_available("EP05") is False
    assert "broken" in messages[0]


def test_missing_pack_enum_is_not_available(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When the game module has no Pack, the pack is not available and the traceback is logged."""
    monkeypatch.setattr(sims4, "common", SimpleNamespace())

    assert pack_detection.is_pack_available("EP05") is False
    assert "AttributeError" in messages[0]


def entry_requiring(death_id: str, *pack_names: str) -> DeathEntry:
    """Return a valid entry with the given id that needs the given packs."""
    return dataclasses.replace(base_game.ENTRIES[0], death_id=death_id, required_packs=pack_names)


@pytest.fixture
def available_packs(monkeypatch: pytest.MonkeyPatch) -> Mock:
    """Give the game module three packs, with a check that says yes only to the values added to `installed`."""
    check = Mock(installed=set())
    check.side_effect = check.installed.__contains__
    monkeypatch.setattr(sims4.common, "Pack", SimpleNamespace(name_to_value={"EP05": 5, "EP08": 8, "EP21": 21}))
    monkeypatch.setattr(sims4.common, "is_available_pack", check)
    return check


def test_entry_without_packs_is_kept_without_asking_the_game(available_packs: Mock, messages: List[str]) -> None:
    """When an entry needs no pack, it is kept, the game is not asked and nothing is logged."""
    entries = (entry_requiring("base"),)

    assert pack_detection.entries_for_packs(entries) == entries
    available_packs.assert_not_called()
    assert messages == []


@pytest.mark.parametrize(
    "installed, kept",
    [((5,), True), ((), False)],
    ids=["available", "missing"],
)
def test_entry_of_one_pack_needs_it(available_packs: Mock, installed: Tuple[int, ...], kept: bool) -> None:
    """When an entry needs one pack, it is kept only if that pack is available."""
    available_packs.installed.update(installed)
    entries = (entry_requiring("one", "EP05"),)

    assert pack_detection.entries_for_packs(entries) == (entries if kept else ())


@pytest.mark.parametrize(
    "installed, kept",
    [((21, 8), True), ((21,), False), ((8,), False), ((), False)],
    ids=["both", "only_first", "only_second", "neither"],
)
def test_entry_of_two_packs_needs_both(available_packs: Mock, installed: Tuple[int, ...], kept: bool) -> None:
    """When an entry needs two packs, it is kept only if both are available."""
    available_packs.installed.update(installed)
    entries = (entry_requiring("two", "EP21", "EP08"),)

    assert pack_detection.entries_for_packs(entries) == (entries if kept else ())


def test_unknown_pack_among_known_ones_leaves_the_entry_out(available_packs: Mock, messages: List[str]) -> None:
    """When one of the needed packs is not a pack of the game, the entry is left out and the name is logged."""
    available_packs.installed.add(5)

    assert pack_detection.entries_for_packs((entry_requiring("typo", "EP05", "EP99"),)) == ()
    assert "'typo' (missing EP99)" in messages[-1]


@pytest.mark.parametrize(
    "malformed",
    ["not an entry", dataclasses.replace(base_game.ENTRIES[0], death_id="bad", required_packs=None)],
    ids=["not_an_entry", "packs_not_iterable"],
)
def test_malformed_entry_is_dropped_and_the_others_are_kept(available_packs: Mock, messages: List[str], malformed: Any) -> None:
    """When the packs of one entry cannot be read, it is dropped and logged, and the other entries are kept."""
    base = entry_requiring("base")

    assert pack_detection.entries_for_packs((malformed, base)) == (base,)
    assert "Traceback" in messages[0]


def test_kept_entries_keep_their_order_and_one_line_names_the_rest(available_packs: Mock, messages: List[str]) -> None:
    """When some entries miss packs, the others keep their order and one line names each death with its missing packs."""
    available_packs.installed.add(5)
    first, second = entry_requiring("first", "EP05"), entry_requiring("second")
    cuckoo, ocean = entry_requiring("cuckoo", "EP21", "EP08"), entry_requiring("ocean", "EP05", "EP08")

    assert pack_detection.entries_for_packs((first, cuckoo, second, ocean)) == (first, second)
    assert messages == ["Deaths left out for their packs: 'cuckoo' (missing EP21, EP08); 'ocean' (missing EP08)."]
