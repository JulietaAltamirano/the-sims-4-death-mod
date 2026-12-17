import dataclasses

import pytest

from death_menu import death_catalog


def make_entry() -> death_catalog.DeathEntry:
    """Create a valid entry that only sets the required fields."""
    return death_catalog.DeathEntry("fire", 0x1, "accidents", 77372, frozenset({"ADULT"}))


def test_optional_fields_default_to_no_restrictions() -> None:
    """When an entry sets only the required fields, it needs no pack, excludes no occult and has no condition."""
    entry = make_entry()

    assert entry.required_packs == ()
    assert entry.excluded_occults == frozenset()
    assert entry.conditions == ()


def test_entries_cannot_be_changed() -> None:
    """When a field of an entry is assigned, the assignment fails."""
    entry = make_entry()

    with pytest.raises(dataclasses.FrozenInstanceError):
        entry.death_id = "other"


def test_age_names_are_the_eight_ages_of_the_game() -> None:
    """When the age names are read, they are the eight ages of the game."""
    assert death_catalog.AGE_NAMES == {"BABY", "INFANT", "TODDLER", "CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER"}
