from types import SimpleNamespace
from typing import Any, FrozenSet, Iterable, List

import pytest

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu import occult_compatibility
from death_menu import tuning_lookup


def make_entry(death_id: str, excluded: Iterable[str] = (), required: Any = None) -> death_catalog.DeathEntry:
    """Build an adult Accidents entry with the given occult rules."""
    return death_catalog.DeathEntry(
        death_id,
        hash(death_id),
        menu_categories.ACCIDENTS,
        1,
        frozenset({"ADULT"}),
        excluded_occults=frozenset(excluded),
        required_occult=required,
    )


def make_sim_info(*traits: int) -> SimpleNamespace:
    """Build a fake sim_info that has the given trait ids."""
    return SimpleNamespace(has_trait=lambda trait: trait in traits)


@pytest.fixture(autouse=True)
def loaded_traits(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every trait load as its own id."""
    monkeypatch.setattr(tuning_lookup, "loaded_tuning", lambda _, tuning_id: tuning_id)


def test_every_known_occult_has_a_trait() -> None:
    """When the trait table is read, it has exactly the occults the catalog accepts."""
    assert set(occult_compatibility.OCCULT_TRAIT_IDS) == death_catalog.KNOWN_OCCULTS


def test_sim_with_no_occult_trait_has_no_occult() -> None:
    """When the Sim has none of the traits, no occult is returned."""
    assert occult_compatibility.occults_of(make_sim_info(1)) == frozenset()


@pytest.mark.parametrize("name, trait_id", list(occult_compatibility.OCCULT_TRAIT_IDS.items()))
def test_each_trait_gives_its_occult(name: str, trait_id: int) -> None:
    """When the Sim has the trait of an occult, only that name is returned."""
    assert occult_compatibility.occults_of(make_sim_info(trait_id)) == {name}


def test_sim_with_two_occults_has_both() -> None:
    """When the Sim has the traits of two occults, both names are returned."""
    sim_info = make_sim_info(149527, 199043)

    assert occult_compatibility.occults_of(sim_info) == {death_catalog.VAMPIRE, death_catalog.MERMAID}


def test_trait_that_is_not_loaded_is_skipped(monkeypatch: pytest.MonkeyPatch) -> None:
    """When the pack of a trait is not loaded, the Sim is not asked about it and does not have the occult."""
    monkeypatch.setattr(tuning_lookup, "loaded_tuning", lambda _, tuning_id: None)
    sim_info = SimpleNamespace()

    assert occult_compatibility.occults_of(sim_info) == frozenset()


def test_unreadable_traits_give_no_occult_and_are_logged(messages: List[str]) -> None:
    """When the Sim's traits cannot be read, no occult is returned and the traceback is logged."""
    assert occult_compatibility.occults_of(SimpleNamespace()) == frozenset()
    assert "AttributeError" in messages[0]


@pytest.mark.parametrize(
    "occults, expected",
    [
        (frozenset(), ("any", "no_vampire")),
        (frozenset({death_catalog.VAMPIRE}), ("any",)),
        (frozenset({death_catalog.FAIRY}), ("any", "no_vampire", "fairy_only")),
        (frozenset({death_catalog.VAMPIRE, death_catalog.FAIRY}), ("any", "fairy_only")),
        (frozenset({death_catalog.SERVO}), ()),
    ],
    ids=["human", "excluded", "required_present", "two_occults", "servo"],
)
def test_entries_follow_the_occult_rules(occults: FrozenSet[str], expected: Iterable[str]) -> None:
    """When entries exclude or require an occult, only the ones the occults allow are kept, in order; a servo keeps none."""
    entries = (
        make_entry("any"),
        make_entry("no_vampire", excluded=(death_catalog.VAMPIRE,)),
        make_entry("fairy_only", required=death_catalog.FAIRY),
    )

    kept = occult_compatibility.entries_for_occults(entries, occults)

    assert tuple(entry.death_id for entry in kept) == tuple(expected)
