import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Tuple

import pytest

from death_menu import death_catalog
from death_menu import death_conditions


STRINGS = Path(__file__).resolve().parents[1] / "package" / "strings" / "en-us.json"
POOL_SURFACE = death_conditions.SurfaceType.SURFACETYPE_POOL
POOL_KEY = 0xCB1AA763
OUTDOORS_KEY = 0x90139E20
OUT_OF_WATER_KEY = 0xC8C103AB
AWAKE_KEY = 0x87548878
TEEN_OR_PRANKSTER_KEY = 0x7A4DFF52


def make_sim(surface: Any = POOL_SURFACE, in_pool: bool = True, hidden: bool = False, is_outside: Any = True) -> SimpleNamespace:
    """Build a fake Sim standing where the arguments say."""
    return SimpleNamespace(
        routing_surface=SimpleNamespace(type=surface), in_pool=in_pool, is_hidden=lambda: hidden, is_outside=is_outside
    )


def test_every_known_condition_has_a_check() -> None:
    """When the registry is read, it has exactly the condition ids the catalog accepts."""
    assert set(death_conditions.CONDITIONS) == death_catalog.KNOWN_CONDITIONS


def test_every_tooltip_has_an_english_text() -> None:
    """When the string table is read, each condition's tooltip key has a non-empty English text."""
    texts = {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}

    for condition in death_conditions.CONDITIONS.values():
        assert texts[condition.tooltip_key_id].strip()


@pytest.mark.parametrize(
    "sim, key",
    [
        (make_sim(), None),
        (make_sim(surface="ground", in_pool=False), POOL_KEY),
        (make_sim(in_pool=False), POOL_KEY),
    ],
    ids=["in_a_pool", "on_land", "in_the_ocean"],
)
def test_swimming_in_pool_needs_the_pool_surface_and_a_pool(sim: SimpleNamespace, key: Any) -> None:
    """When the Sim is on a pool surface inside a pool, the condition holds; on land or in the ocean it does not."""
    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.SWIMMING_IN_POOL,)) == key


@pytest.mark.parametrize(
    "sim, key",
    [
        (make_sim(), None),
        (make_sim(is_outside=False), OUTDOORS_KEY),
        (make_sim(is_outside=None), OUTDOORS_KEY),
        (make_sim(hidden=True), OUTDOORS_KEY),
    ],
    ids=["outside", "inside", "unreadable_location", "hidden"],
)
def test_outdoors_needs_a_visible_sim_with_no_roof(sim: SimpleNamespace, key: Any) -> None:
    """When a visible Sim has no roof, the condition holds; inside, hidden or in an unreadable place it does not."""
    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.OUTDOORS,)) == key


@pytest.mark.parametrize(
    "sim, key",
    [
        (make_sim(surface="ground", in_pool=False), None),
        (make_sim(), OUT_OF_WATER_KEY),
        (make_sim(in_pool=False), OUT_OF_WATER_KEY),
    ],
    ids=["on_land", "in_a_pool", "in_the_ocean"],
)
def test_out_of_water_needs_a_sim_that_is_not_swimming(sim: SimpleNamespace, key: Any) -> None:
    """When the Sim is on land, the condition holds; swimming in a pool or in the ocean it does not."""
    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.OUT_OF_WATER,)) == key


def load_tunings(monkeypatch: pytest.MonkeyPatch, tunings: Dict[int, str]) -> None:
    """Make the game's instance managers hold the given tunings, keyed by their id."""
    manager = SimpleNamespace(types=tunings)
    monkeypatch.setattr(death_conditions.services, "get_instance_manager", lambda _: manager)
    monkeypatch.setattr(death_conditions.sims4.resources, "get_resource_key", lambda tuning_id, _: tuning_id)


@pytest.mark.parametrize("buffs, key", [((), None), (("asleep",), AWAKE_KEY)], ids=["awake", "asleep"])
def test_awake_needs_a_sim_without_the_asleep_buff(monkeypatch: pytest.MonkeyPatch, buffs: Tuple[str, ...], key: Any) -> None:
    """When the Sim does not have the asleep buff, the condition holds; with it, it does not."""
    load_tunings(monkeypatch, {27147: "asleep"})
    sim = SimpleNamespace(has_buff=lambda buff_type: buff_type in buffs)

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.AWAKE,)) == key


@pytest.mark.parametrize(
    "age_name, traits, loaded, key",
    [
        ("TEEN", (), {}, None),
        ("ADULT", ("prankster",), {292269: "prankster"}, None),
        ("ADULT", (), {292269: "prankster"}, TEEN_OR_PRANKSTER_KEY),
        ("ADULT", (), {}, TEEN_OR_PRANKSTER_KEY),
    ],
    ids=["teen", "adult_prankster", "other_adult", "trait_not_loaded"],
)
def test_teen_or_prankster_needs_the_age_or_the_trait(
    monkeypatch: pytest.MonkeyPatch, age_name: str, traits: Tuple[str, ...], loaded: Dict[int, str], key: Any
) -> None:
    """When the Sim is a teen or has the Prankster trait, the condition holds; any other Sim does not meet it."""
    load_tunings(monkeypatch, loaded)
    sim_info = SimpleNamespace(age=SimpleNamespace(name=age_name), has_trait=lambda trait: trait in traits)

    assert death_conditions.unmet_tooltip_key(SimpleNamespace(sim_info=sim_info), (death_catalog.TEEN_OR_PRANKSTER,)) == key


def test_no_conditions_leave_nothing_unmet() -> None:
    """When a death needs no condition, no tooltip key is returned, whatever the Sim."""
    assert death_conditions.unmet_tooltip_key(SimpleNamespace(), ()) is None


def test_first_unmet_condition_gives_the_tooltip() -> None:
    """When two conditions do not hold, the tooltip key of the first one is returned."""
    sim = make_sim(in_pool=False, is_outside=False)

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.OUTDOORS, death_catalog.SWIMMING_IN_POOL)) == OUTDOORS_KEY


def test_check_that_raises_counts_as_unmet_and_is_logged(messages: List[str]) -> None:
    """When a check raises, its tooltip key is returned and the traceback is logged."""
    assert death_conditions.unmet_tooltip_key(SimpleNamespace(), (death_catalog.OUTDOORS,)) == OUTDOORS_KEY
    assert "AttributeError" in messages[0]
