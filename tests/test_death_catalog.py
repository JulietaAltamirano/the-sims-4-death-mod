import dataclasses
from typing import Any, List

import pytest

from death_menu import death_catalog
from death_menu import log
from death_menu import menu_categories


def make_entry(**changes: Any) -> death_catalog.DeathEntry:
    """Create a valid entry that only sets the required fields, except for the given changes."""
    entry = death_catalog.DeathEntry("fire", 0x1, menu_categories.ACCIDENTS, 77372, frozenset({"ADULT"}))
    return dataclasses.replace(entry, **changes)


@pytest.fixture
def messages(monkeypatch: pytest.MonkeyPatch) -> List[str]:
    """Collect the messages written to the log instead of writing them to a file."""
    collected: List[str] = []
    monkeypatch.setattr(log, "log", collected.append)
    return collected


@pytest.fixture(autouse=True)
def empty_catalog(monkeypatch: pytest.MonkeyPatch) -> None:
    """Start every test with no catalog loaded, and restore the module state afterwards."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())


def test_optional_fields_default_to_no_restrictions() -> None:
    """When an entry sets only the required fields, it has no pack, occult or condition limits and pregnancy blocks it."""
    entry = make_entry()

    assert entry.required_packs == ()
    assert entry.excluded_occults == frozenset()
    assert entry.required_occult is None
    assert entry.conditions == ()
    assert entry.blocked_by_pregnancy is True
    assert entry.target is None


def test_target_defaults_to_optional_and_usable_in_any_state() -> None:
    """When a target sets only its ids and tooltip, the death does not require it and no state makes it unusable."""
    target = death_catalog.DeathTarget(frozenset({1}), 0x2)

    assert target.unusable_state_ids == frozenset()
    assert target.is_required is False


def test_entries_cannot_be_changed() -> None:
    """When a field of an entry is assigned, the assignment fails."""
    entry = make_entry()

    with pytest.raises(dataclasses.FrozenInstanceError):
        entry.death_id = "other"


def test_age_names_are_the_eight_ages_of_the_game() -> None:
    """When the age names are read, they are the eight ages of the game."""
    assert death_catalog.AGE_NAMES == {"BABY", "INFANT", "TODDLER", "CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER"}


def test_valid_entries_are_kept_in_their_order(messages: List[str]) -> None:
    """When every entry is valid, the catalog has all of them in the given order and nothing is logged."""
    entries = [make_entry(), make_entry(death_id="drown", name_key_id=0x2), make_entry(death_id="cold", name_key_id=0x3)]

    assert death_catalog.build_catalog(entries) == tuple(entries)
    assert messages == []


@pytest.mark.parametrize(
    "changes, reason",
    [
        ({"death_id": "first"}, "its id is already used"),
        ({"name_key_id": 0x1}, "its name key 0x1 is already used"),
        ({"category": "missing"}, "is not one that holds deaths"),
        ({"category": menu_categories.ROOT}, "is not one that holds deaths"),
        ({"category": menu_categories.PACK_SPECIFIC}, "is not one that holds deaths"),
        ({"ages": frozenset()}, "it has no ages"),
        ({"ages": frozenset({"ADULT", "GIANT"})}, "unknown ages: GIANT"),
        ({"excluded_occults": frozenset({death_catalog.VAMPIRE, "human"})}, "unknown occults: human"),
        ({"required_occult": "alien"}, "unknown occults: alien"),
        ({"conditions": ("unregistered",)}, "unknown conditions: unregistered"),
        ({"variants": (death_catalog.DeathVariant("unregistered", 1),)}, "unknown situations: unregistered"),
        ({"target": death_catalog.DeathTarget(frozenset(), 0x9)}, "its target has no object ids"),
        ({"meal": death_catalog.DeathMeal(frozenset(), 1, 0x9)}, "its meal has no dish ids"),
    ],
    ids=[
        "same_id", "same_name_key", "unknown_category", "root_category", "pack_specific_category", "no_ages", "unknown_age",
        "unknown_excluded_occult", "unknown_required_occult", "unknown_condition", "unknown_situation", "target_without_ids",
        "meal_without_dishes",
    ],
)
def test_invalid_entry_is_dropped_and_logged(messages: List[str], changes: Any, reason: str) -> None:
    """When an entry repeats an id or key, or has a bad category, age, occult, condition, situation, target or meal, only it is dropped."""
    first = make_entry(death_id="first", name_key_id=0x1)
    invalid = make_entry(**dict({"death_id": "bad", "name_key_id": 0x2}, **changes))
    last = make_entry(death_id="last", name_key_id=0x3)

    catalog = death_catalog.build_catalog([first, invalid, last])

    assert catalog == (first, last)
    assert len(messages) == 1 and reason in messages[0] and repr(invalid.death_id) in messages[0]


@pytest.mark.parametrize(
    "changes",
    [
        {"ages": ["ADULT"]},
        {"category": []},
        {"name_key_id": []},
        {"excluded_occults": None},
        {"conditions": None},
    ],
    ids=["ages_as_list", "unhashable_category", "unhashable_name_key", "no_occult_set", "no_condition_tuple"],
)
def test_entry_with_a_value_of_the_wrong_type_is_dropped_and_logged(messages: List[str], changes: Any) -> None:
    """When the checks of an entry raise, only that entry is dropped and the error is logged with its id."""
    first = make_entry(death_id="first", name_key_id=0x1)
    malformed = make_entry(**dict({"death_id": "bad", "name_key_id": 0x2}, **changes))
    last = make_entry(death_id="last", name_key_id=0x3)

    assert death_catalog.build_catalog([first, malformed, last]) == (first, last)
    assert len(messages) == 1 and "'bad'" in messages[0] and "TypeError" in messages[0]


def test_item_that_is_not_an_entry_is_dropped_and_logged(messages: List[str]) -> None:
    """When an item has none of the fields of an entry, it is dropped and logged, and the entries are kept."""
    entry = make_entry()

    assert death_catalog.build_catalog(["not an entry", entry]) == (entry,)
    assert len(messages) == 1 and "'not an entry'" in messages[0] and "AttributeError" in messages[0]


def test_entry_with_known_occults_is_kept(messages: List[str]) -> None:
    """When an entry excludes and requires known occults, it is kept and nothing is logged."""
    entry = make_entry(excluded_occults=death_catalog.KNOWN_OCCULTS, required_occult=death_catalog.FAIRY)

    assert death_catalog.build_catalog([entry]) == (entry,)
    assert messages == []


def test_condition_is_accepted_once_registered(monkeypatch: pytest.MonkeyPatch, messages: List[str]) -> None:
    """When a condition id is registered, an entry that names it is kept."""
    monkeypatch.setattr(death_catalog, "KNOWN_CONDITIONS", frozenset({"on_active_lot"}))
    entry = make_entry(conditions=("on_active_lot",))

    assert death_catalog.build_catalog([entry]) == (entry,)
    assert messages == []


@pytest.mark.parametrize("condition_id", [death_catalog.SWIMMING, death_catalog.OUTDOORS])
def test_entry_with_a_known_condition_is_kept(condition_id: str, messages: List[str]) -> None:
    """When an entry names one of the catalog's conditions, it is kept and nothing is logged."""
    entry = make_entry(conditions=(condition_id,))

    assert death_catalog.build_catalog([entry]) == (entry,)
    assert messages == []


def test_catalog_is_empty_before_the_first_load() -> None:
    """When the catalog is read before anything is loaded, it has no entries."""
    assert death_catalog.active_entries() == ()


def test_load_keeps_only_the_valid_entries(messages: List[str]) -> None:
    """When entries are loaded, the active catalog holds the valid ones and the invalid one is logged."""
    valid = make_entry()
    invalid = make_entry(death_id="bad", name_key_id=0x2, ages=frozenset())

    death_catalog.load([valid, invalid])

    assert death_catalog.active_entries() == (valid,)
    assert len(messages) == 1


def test_loading_again_replaces_the_catalog(messages: List[str]) -> None:
    """When the same entries are loaded twice, as on a pack hot-load, the catalog has each entry once."""
    entries = [make_entry(), make_entry(death_id="drown", name_key_id=0x2)]

    death_catalog.load(entries)
    death_catalog.load(entries)

    assert death_catalog.active_entries() == tuple(entries)
    assert messages == []
