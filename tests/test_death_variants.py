import dataclasses
from types import SimpleNamespace
from typing import Any, Dict, List

import pytest

from death_menu import death_catalog
from death_menu import death_variants
from death_menu import tuning_lookup
from interaction_fakes import make_entry


POOL_SURFACE = death_variants.SurfaceType.SURFACETYPE_POOL
OWN_ID = 100
VARIANT_ID = 200


def make_variant_entry(*situations: str) -> death_catalog.DeathEntry:
    """Build an entry with one variant per situation, numbered from VARIANT_ID."""
    variants = tuple(death_catalog.DeathVariant(situation, VARIANT_ID + index) for index, situation in enumerate(situations))
    return dataclasses.replace(make_entry(native_interaction_id=OWN_ID), variants=variants)


def make_game(monkeypatch: pytest.MonkeyPatch, tunings: Dict[int, Any], region: Any = None) -> None:
    """Make the game hold the given tunings, keyed by their id, and be in the given region."""
    manager = SimpleNamespace(types=tunings)
    monkeypatch.setattr(tuning_lookup.services, "get_instance_manager", lambda _: manager)
    monkeypatch.setattr(tuning_lookup.sims4.resources, "get_resource_key", lambda tuning_id, _: tuning_id)
    monkeypatch.setattr(death_variants.services, "current_region", lambda: region)


def test_every_known_situation_has_a_check() -> None:
    """When the registry is read, it has exactly the situation ids the catalog accepts."""
    assert set(death_variants.SITUATION_CHECKS) == death_catalog.KNOWN_SITUATIONS


def test_entry_without_variants_runs_its_own_interaction() -> None:
    """When the entry has no variants, its own interaction is returned without reading the Sim."""
    assert death_variants.interaction_id_for(None, make_entry(native_interaction_id=OWN_ID)) == OWN_ID


@pytest.mark.parametrize(
    "surface, in_pool, expected",
    [(POOL_SURFACE, False, VARIANT_ID), (POOL_SURFACE, True, OWN_ID), ("ground", False, OWN_ID)],
    ids=["in_the_ocean", "in_a_pool", "on_land"],
)
def test_ocean_variant_needs_the_pool_surface_outside_a_pool(surface: Any, in_pool: bool, expected: int) -> None:
    """When the Sim swims in the ocean, the variant runs; in a pool or on land the entry's own interaction runs."""
    sim = SimpleNamespace(routing_surface=SimpleNamespace(type=surface), in_pool=in_pool)

    assert death_variants.interaction_id_for(sim, make_variant_entry(death_catalog.IN_OCEAN)) == expected


@pytest.mark.parametrize(
    "loaded, region, expected",
    [
        ({death_variants.JUNGLE_REGION_ID: "jungle"}, "jungle", VARIANT_ID),
        ({death_variants.JUNGLE_REGION_ID: "jungle"}, "town", OWN_ID),
        ({}, None, OWN_ID),
    ],
    ids=["in_the_jungle", "elsewhere", "pack_missing_and_no_region"],
)
def test_jungle_variant_needs_the_jungle_region(
    monkeypatch: pytest.MonkeyPatch, loaded: Dict[int, str], region: Any, expected: int
) -> None:
    """When the current region is the jungle, the variant runs; elsewhere, or without the pack, it does not."""
    make_game(monkeypatch, loaded, region)

    assert death_variants.interaction_id_for(None, make_variant_entry(death_catalog.IN_JUNGLE)) == expected


@pytest.mark.parametrize(
    "loaded, buffs, expected",
    [
        ({death_variants.FOOD_SHARING_BUFF_ID: "sad"}, ("sad",), VARIANT_ID),
        ({death_variants.FOOD_SHARING_BUFF_ID: "sad"}, (), OWN_ID),
        ({}, (), OWN_ID),
    ],
    ids=["with_the_buff", "without_it", "buff_not_loaded"],
)
def test_food_sharing_variant_needs_the_buff(
    monkeypatch: pytest.MonkeyPatch, loaded: Dict[int, str], buffs: tuple, expected: int
) -> None:
    """When the Sim has the food-sharing buff, the variant runs; without the buff or its pack it does not."""
    make_game(monkeypatch, loaded)
    sim = SimpleNamespace(has_buff=lambda buff: buff in buffs)

    assert death_variants.interaction_id_for(sim, make_variant_entry(death_catalog.HAS_FOOD_SHARING_BUFF)) == expected


def test_first_variant_that_holds_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    """When the second and third situations hold, the interaction of the second variant is returned."""
    make_game(monkeypatch, {death_variants.JUNGLE_REGION_ID: "jungle", death_variants.FOOD_SHARING_BUFF_ID: "sad"}, "jungle")
    sim = SimpleNamespace(routing_surface=SimpleNamespace(type="ground"), in_pool=False, has_buff=lambda _: True)
    entry = make_variant_entry(death_catalog.IN_OCEAN, death_catalog.IN_JUNGLE, death_catalog.HAS_FOOD_SHARING_BUFF)

    assert death_variants.interaction_id_for(sim, entry) == VARIANT_ID + 1


def test_check_that_raises_runs_the_own_interaction_and_is_logged(messages: List[str]) -> None:
    """When a check raises, the entry's own interaction is returned and the traceback is logged."""
    entry = make_variant_entry(death_catalog.IN_OCEAN)

    assert death_variants.interaction_id_for(SimpleNamespace(), entry) == OWN_ID
    assert "AttributeError" in messages[0]


BED = "bed"


def make_state_entry() -> death_catalog.DeathEntry:
    """Build an entry whose target has two state variants, for the states 1 and 2."""
    target = death_catalog.DeathTarget(frozenset({10}), 0x1, state_variants=((1, VARIANT_ID), (2, VARIANT_ID + 1)))
    return dataclasses.replace(make_entry(native_interaction_id=OWN_ID), target=target)


@pytest.mark.parametrize(
    "states, target_object, expected",
    [((1, 2), BED, VARIANT_ID), ((2,), BED, VARIANT_ID + 1), ((), BED, OWN_ID), ((1,), None, OWN_ID)],
    ids=["first_state_wins", "second_state", "no_state", "no_object"],
)
def test_state_variant_needs_the_found_object_in_that_state(
    monkeypatch: pytest.MonkeyPatch, states: tuple, target_object: Any, expected: int
) -> None:
    """When the found object is in a variant's state, its interaction runs; with no such state or no object, the entry's own."""
    monkeypatch.setattr(death_variants.death_targets, "has_state", lambda _, state_id: state_id in states)

    assert death_variants.interaction_id_for(None, make_state_entry(), target_object) == expected


def test_object_state_that_raises_runs_the_own_interaction_and_is_logged(
    monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When reading the object's states raises, the entry's own interaction is returned and the error is logged."""
    def raise_error(*_: Any) -> bool:
        """Stand in for a broken object."""
        raise RuntimeError("no states")

    monkeypatch.setattr(death_variants.death_targets, "has_state", raise_error)

    assert death_variants.interaction_id_for(None, make_state_entry(), BED) == OWN_ID
    assert "no states" in messages[0]
