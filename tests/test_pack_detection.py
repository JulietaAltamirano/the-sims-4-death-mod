from types import SimpleNamespace
from typing import List
from unittest.mock import Mock

import pytest
import sims4.common

from death_menu import pack_detection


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
