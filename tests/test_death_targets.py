from typing import Any, List, Optional
from unittest.mock import Mock

import pytest

from death_menu import death_catalog
from death_menu import death_targets

OBJECT_ID = 100
BROKEN_STATE_ID = 200
TARGET = death_catalog.DeathTarget(frozenset({OBJECT_ID}), 0x1, unusable_state_ids=frozenset({BROKEN_STATE_ID}))


# Class responsibility: Stand in for a position, of which the search only measures the distance to another one.
class FakePosition:
    def __init__(self, x: float) -> None:
        """Keep the coordinate on a line."""
        self.x = x

    def __sub__(self, other: "FakePosition") -> "FakePosition":
        """Return the difference between two positions."""
        return FakePosition(self.x - other.x)

    def magnitude_squared(self) -> float:
        """Return the squared length."""
        return self.x * self.x


SIM = Mock(position=FakePosition(0))


def make_object(distance: float = 1, object_id: int = OBJECT_ID, states: Optional[List[Any]] = None, **changes: Any) -> Mock:
    """Build a usable object at a distance from the Sim, except for the given changes."""
    lot_object = Mock(guid64=object_id, position=FakePosition(distance), self_or_part_in_use=changes.get("in_use", False))
    lot_object.is_on_active_lot.return_value = changes.get("on_lot", True)
    lot_object.is_in_inventory.return_value = changes.get("in_inventory", False)
    lot_object.is_connected.return_value = changes.get("reachable", True)
    lot_object.state_value_active.side_effect = lambda state_value: state_value in (states or [])
    return lot_object


@pytest.fixture
def lot(monkeypatch: pytest.MonkeyPatch) -> List[Mock]:
    """Return the objects of the lot, which each test fills, with every state value loaded as its own id."""
    objects: List[Mock] = []
    monkeypatch.setattr(death_targets.services, "object_manager", lambda: Mock(valid_objects=lambda: objects))
    monkeypatch.setattr(death_targets.tuning_lookup, "loaded_tuning", lambda _, tuning_id: tuning_id)
    return objects


def test_lot_without_the_object_has_no_target(lot: List[Mock]) -> None:
    """When the lot only has other objects, no target is found."""
    lot.append(make_object(object_id=999))

    assert death_targets.find_target(SIM, TARGET) is None


def test_closest_usable_object_is_chosen(lot: List[Mock]) -> None:
    """When several objects are usable, the closest is chosen and the farther ones are not checked for a route."""
    far, near = make_object(distance=9), make_object(distance=2)
    lot.extend((far, near))

    assert death_targets.find_target(SIM, TARGET) is near
    far.is_connected.assert_not_called()


@pytest.mark.parametrize(
    "changes",
    [{"on_lot": False}, {"in_inventory": True}, {"in_use": True}, {"reachable": False}, {"states": [BROKEN_STATE_ID]}],
    ids=["off_lot", "in_inventory", "in_use", "unreachable", "broken"],
)
def test_closer_object_that_cannot_be_used_is_skipped(lot: List[Mock], changes: Any) -> None:
    """When the closest object is off the lot, stored, in use, unreachable or broken, the next usable one is chosen."""
    usable = make_object(distance=9)
    lot.extend((make_object(distance=2, **changes), usable))

    assert death_targets.find_target(SIM, TARGET) is usable


def test_state_that_is_not_loaded_does_not_rule_objects_out(lot: List[Mock], monkeypatch: pytest.MonkeyPatch) -> None:
    """When an unusable state is not loaded, the object is still chosen."""
    monkeypatch.setattr(death_targets.tuning_lookup, "loaded_tuning", lambda *_: None)
    lot.append(make_object())

    assert death_targets.find_target(SIM, TARGET) is lot[0]


def test_object_that_raises_is_logged_and_skipped(lot: List[Mock], messages: List[str]) -> None:
    """When checking an object raises, the error is logged and the next usable one is chosen."""
    failing, usable = make_object(distance=2), make_object(distance=9)
    failing.is_connected.side_effect = RuntimeError("no route")
    lot.extend((failing, usable))

    assert death_targets.find_target(SIM, TARGET) is usable
    assert len(messages) == 1 and "no route" in messages[0]


def test_object_without_a_position_is_logged_and_skipped(lot: List[Mock], messages: List[str]) -> None:
    """When an object's distance cannot be read, the error is logged and the other object is chosen."""
    failing, usable = make_object(), make_object()
    failing.position = None
    lot.extend((failing, usable))

    assert death_targets.find_target(SIM, TARGET) is usable
    assert len(messages) == 1 and "TypeError" in messages[0]


def test_failure_to_read_the_lot_finds_no_target(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When the objects of the lot cannot be read, the error is logged and no target is found."""
    monkeypatch.setattr(death_targets.services, "object_manager", Mock(side_effect=RuntimeError("no zone")))

    assert death_targets.find_target(SIM, TARGET) is None
    assert len(messages) == 1 and "no zone" in messages[0]


HUNGRY_STATE_ID = 300
HUNGRY_TARGET = death_catalog.DeathTarget(
    frozenset({OBJECT_ID}), 0x1, required_state_id=HUNGRY_STATE_ID, wrong_state_tooltip_key_id=0x2
)


def test_closer_object_without_the_required_state_is_skipped(lot: List[Mock]) -> None:
    """When the closest object is not in the required state and a farther one is, the farther one is chosen."""
    hungry = make_object(distance=9, states=[HUNGRY_STATE_ID])
    lot.extend((make_object(distance=2), hungry))

    assert death_targets.find_target(SIM, HUNGRY_TARGET) is hungry


@pytest.mark.parametrize(
    "changes, key",
    [
        ([], 0x1),
        ([{"reachable": False, "states": [HUNGRY_STATE_ID]}], 0x1),
        ([{"reachable": False}], 0x1),
        ([{}], 0x2),
        ([{}, {"distance": 9, "states": [HUNGRY_STATE_ID]}], None),
    ],
    ids=["no_object", "unreachable_in_the_state", "unreachable_not_in_the_state", "wrong_state", "one_in_the_state"],
)
def test_unmet_requirement_says_what_is_wrong_with_the_objects(lot: List[Mock], changes: List[Any], key: Optional[int]) -> None:
    """When no object can be used, the key is of the missing object, or of the state if only that fails; with one, there is none."""
    lot.extend(make_object(**change) for change in changes)

    assert death_targets.unmet_requirement_key(SIM, HUNGRY_TARGET) == key
