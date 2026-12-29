import pytest

from death_menu import age_restrictions
from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.pack_modules import base_game


FIRE = {entry.death_id: entry for entry in base_game.ENTRIES}["fire"]
FIRE_AGES = ("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")
NO_FIRE_AGES = ("BABY", "INFANT", "TODDLER")

TEEN_DEATHS = ("fire", "electrocution", "drowning", "meteorite", "vending_machine", "hunger")
ADULT_DEATHS = ("fire", "electrocution", "drowning", "meteorite", "vending_machine", "laughter", "anger", "embarrassment", "hunger")
# Last, because the catalog keeps the order of the entries.
COWPLANT = ("cowplant",)
BASE_GAME_DEATHS_BY_AGE = (
    ("CHILD", ("fire", "drowning")),
    ("TEEN", TEEN_DEATHS + COWPLANT),
    ("YOUNGADULT", ADULT_DEATHS + COWPLANT),
    ("ADULT", ADULT_DEATHS + COWPLANT),
    ("ELDER", ADULT_DEATHS + ("old_age", "elder_exhaustion") + COWPLANT),
)


def make_entry(death_id: str, *ages: str) -> death_catalog.DeathEntry:
    """Build an Accidents entry that allows the given ages."""
    return death_catalog.DeathEntry(death_id, hash(death_id), menu_categories.ACCIDENTS, 1, frozenset(ages))


@pytest.mark.parametrize("age_name", FIRE_AGES)
def test_fire_is_kept_for_the_ages_its_tuning_allows(age_name: str) -> None:
    """When the catalog is filtered for a child, teen, young adult, adult or elder, the fire entry is kept."""
    assert age_restrictions.entries_for_age((FIRE,), age_name) == (FIRE,)


@pytest.mark.parametrize("age_name", NO_FIRE_AGES)
def test_fire_is_dropped_for_the_youngest_ages(age_name: str) -> None:
    """When the catalog is filtered for a baby, an infant or a toddler, the fire entry is dropped."""
    assert age_restrictions.entries_for_age((FIRE,), age_name) == ()


@pytest.mark.parametrize("age_name, death_ids", BASE_GAME_DEATHS_BY_AGE)
def test_each_age_keeps_its_base_game_deaths(age_name: str, death_ids: tuple) -> None:
    """When the base game entries are filtered for an age, only the deaths that age can have are kept, in catalog order."""
    kept = age_restrictions.entries_for_age(base_game.ENTRIES, age_name)

    assert tuple(entry.death_id for entry in kept) == death_ids


def test_every_age_is_covered_by_the_cases() -> None:
    """When the ages of the cases above are joined, they are exactly the ages the catalog knows."""
    assert set(FIRE_AGES + NO_FIRE_AGES) == death_catalog.AGE_NAMES


def test_unknown_age_matches_nothing() -> None:
    """When the catalog is filtered for an age it does not know, no entry is kept."""
    assert age_restrictions.entries_for_age((FIRE,), "NEWAGE") == ()


def test_empty_catalog_gives_nothing() -> None:
    """When the catalog is empty, no entry is returned for any age."""
    assert age_restrictions.entries_for_age((), "ADULT") == ()


def test_kept_entries_stay_in_catalog_order() -> None:
    """When several entries allow the age, they are returned in catalog order and the others are left out."""
    first = make_entry("first", "ADULT", "ELDER")
    child_only = make_entry("child_only", "CHILD")
    last = make_entry("last", "ADULT")

    assert age_restrictions.entries_for_age([first, child_only, last], "ADULT") == (first, last)
