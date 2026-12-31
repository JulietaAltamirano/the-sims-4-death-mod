import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Tuple

import pytest

from death_menu import death_catalog
from death_menu import death_conditions
from death_menu import tuning_lookup


STRINGS = Path(__file__).resolve().parents[1] / "package" / "strings" / "en-us.json"
POOL_SURFACE = death_conditions.SurfaceType.SURFACETYPE_POOL
SWIMMING_KEY = 0xE0AE878C
OUTDOORS_KEY = 0x90139E20
OUT_OF_WATER_KEY = 0xC8C103AB
TEEN_OR_PRANKSTER_KEY = 0x7A4DFF52
DRAINED_KEY = 0x33CC267F
VAMPIRE_IN_OCEAN_KEY = 0xC9B59F10
MUNDANE_CALLING_KEY = 0x659201FC
CRINGE_KEY = 0xD234C93C
SHADY_KEY = 0xA64BE7C9
SHOCKED_GIGGLES_KEY = 0x3D6C656B
WEREBIES_KEY = 0x835BE5D6
ADVENTURE_AWAITS_KEY = 0x0F353F67
ANGER_BOMB_KEY = 0x3DC44C13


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
    "posture, swimming_key, not_swimming_key",
    [
        ("swim", None, OUT_OF_WATER_KEY),
        ("water_scooter", SWIMMING_KEY, OUT_OF_WATER_KEY),
        ("canoe", SWIMMING_KEY, None),
        ("float", SWIMMING_KEY, None),
        ("stand", SWIMMING_KEY, None),
    ],
)
def test_swimming_conditions_follow_the_posture(
    monkeypatch: pytest.MonkeyPatch, posture: str, swimming_key: Any, not_swimming_key: Any
) -> None:
    """When the Sim swims, only SWIMMING holds; on a scooter neither does; on a canoe, a float or land only NOT_SWIMMING does."""
    load_tunings(monkeypatch, {39398: "swim", 199821: "water_scooter"})
    sim = SimpleNamespace(posture_state=SimpleNamespace(aspects=[SimpleNamespace(posture_type=posture)]))

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.SWIMMING,)) == swimming_key
    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.NOT_SWIMMING,)) == not_swimming_key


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
    monkeypatch.setattr(tuning_lookup.services, "get_instance_manager", lambda _: manager)
    monkeypatch.setattr(tuning_lookup.sims4.resources, "get_resource_key", lambda tuning_id, _: tuning_id)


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


@pytest.mark.parametrize(
    "buffs, loaded, key",
    [
        (("drained",), {12396: "drained"}, None),
        (("reaped",), {12396: "drained", 420855: "reaped"}, None),
        (("withered",), {420856: "withered"}, None),
        ((), {12396: "drained"}, DRAINED_KEY),
        ((), {}, DRAINED_KEY),
    ],
    ids=["drained", "first_ep17_buff", "second_ep17_buff", "no_buff", "buffs_not_loaded"],
)
def test_drained_needs_one_of_the_buffs_of_the_cowplant(
    monkeypatch: pytest.MonkeyPatch, buffs: Tuple[str, ...], loaded: Dict[int, str], key: Any
) -> None:
    """When the Sim has any of the three buffs the death accepts, the condition holds; without them it does not."""
    load_tunings(monkeypatch, loaded)
    sim = SimpleNamespace(has_buff=lambda buff: buff in buffs)

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.DRAINED,)) == key


@pytest.mark.parametrize(
    "sim, is_vampire, key",
    [
        (make_sim(surface="ground", in_pool=False), True, VAMPIRE_IN_OCEAN_KEY),
        (make_sim(), True, VAMPIRE_IN_OCEAN_KEY),
        (make_sim(in_pool=False), True, None),
        (make_sim(), False, None),
    ],
    ids=["vampire_on_land", "vampire_in_a_pool", "vampire_in_the_ocean", "other_sim_in_a_pool"],
)
def test_vampire_in_ocean_holds_back_only_vampires_out_of_the_ocean(
    monkeypatch: pytest.MonkeyPatch, sim: SimpleNamespace, is_vampire: bool, key: Any
) -> None:
    """When a vampire is out of the ocean, the condition does not hold; in the ocean, or for another Sim, it does."""
    occults = frozenset({death_catalog.VAMPIRE}) if is_vampire else frozenset()
    monkeypatch.setattr(death_conditions.occult_compatibility, "occults_of", lambda _: occults)
    sim.sim_info = None

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.VAMPIRE_IN_OCEAN,)) == key


@pytest.mark.parametrize(
    "buffs, loaded, key",
    [(("mortal",), {441510: "mortal"}, MUNDANE_CALLING_KEY), ((), {441510: "mortal"}, None), ((), {}, None)],
    ids=["with_the_moodlet", "without_the_moodlet", "buff_not_loaded"],
)
def test_no_mundane_calling_needs_a_sim_without_the_moodlet(
    monkeypatch: pytest.MonkeyPatch, buffs: Tuple[str, ...], loaded: Dict[int, str], key: Any
) -> None:
    """When the Sim has Mundane Calling, the condition does not hold; otherwise, or without the pack, it does."""
    load_tunings(monkeypatch, loaded)
    sim = SimpleNamespace(has_buff=lambda buff: buff in buffs)

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.NO_MUNDANE_CALLING,)) == key


@pytest.mark.parametrize(
    "condition_id, trait_id, key",
    [(death_catalog.NO_CRINGE, 341153, CRINGE_KEY), (death_catalog.NO_SHADY, 396064, SHADY_KEY)],
    ids=["cringe", "shady"],
)
@pytest.mark.parametrize(
    "has_trait, is_loaded, is_refused",
    [(True, True, True), (False, True, False), (True, False, False)],
    ids=["with_the_trait", "without_the_trait", "trait_not_loaded"],
)
def test_laughter_needs_a_sim_without_the_personality_trait(
    monkeypatch: pytest.MonkeyPatch, condition_id: str, trait_id: int, key: int, has_trait: bool, is_loaded: bool, is_refused: bool
) -> None:
    """When the Sim has the Cringe or Shady trait, its condition does not hold; otherwise, or without the pack, it does."""
    load_tunings(monkeypatch, {trait_id: "trait"} if is_loaded else {})
    sim = SimpleNamespace(sim_info=SimpleNamespace(has_trait=lambda trait: has_trait and trait == "trait"))

    assert death_conditions.unmet_tooltip_key(sim, (condition_id,)) == (key if is_refused else None)


@pytest.mark.parametrize(
    "condition_id, buff_id, key",
    [
        (death_catalog.NO_SHOCKED_GIGGLES, 372275, SHOCKED_GIGGLES_KEY),
        (death_catalog.NO_WEREBIES, 288320, WEREBIES_KEY),
        (death_catalog.NO_WEREBIES, 288321, WEREBIES_KEY),
        (death_catalog.NO_ADVENTURE_AWAITS, 478659, ADVENTURE_AWAITS_KEY),
    ],
    ids=["shocked_giggles", "first_werebies", "second_werebies", "adventure_awaits"],
)
@pytest.mark.parametrize(
    "has_buff, is_loaded, is_refused",
    [(True, True, True), (False, True, False), (True, False, False)],
    ids=["with_the_moodlet", "without_the_moodlet", "buff_not_loaded"],
)
def test_death_needs_a_sim_without_the_preventing_moodlet(
    monkeypatch: pytest.MonkeyPatch, condition_id: str, buff_id: int, key: int, has_buff: bool, is_loaded: bool, is_refused: bool
) -> None:
    """When the Sim has a moodlet that prevents the death, its condition does not hold; otherwise, or without the pack, it does."""
    load_tunings(monkeypatch, {buff_id: "buff"} if is_loaded else {})
    sim = SimpleNamespace(has_buff=lambda buff: has_buff and buff == "buff")

    assert death_conditions.unmet_tooltip_key(sim, (condition_id,)) == (key if is_refused else None)


@pytest.mark.parametrize(
    "value, is_loaded, key",
    [(180, True, ANGER_BOMB_KEY), (1, True, ANGER_BOMB_KEY), (0, True, None), (None, True, None), (180, False, None)],
    ids=["just_given", "about_to_end", "at_zero", "without_the_statistic", "statistic_not_loaded"],
)
def test_anger_needs_a_sim_without_an_anger_bomb(
    monkeypatch: pytest.MonkeyPatch, value: Any, is_loaded: bool, key: Any
) -> None:
    """When the Anger Bomb statistic is over 0, the condition does not hold; at 0, without it or without the pack, it does."""
    load_tunings(monkeypatch, {200818: "anger_bomb"} if is_loaded else {})
    instance = None if value is None else SimpleNamespace(get_user_value=lambda: value)
    tracker = SimpleNamespace(get_statistic=lambda statistic: instance)
    sim = SimpleNamespace(sim_info=SimpleNamespace(get_tracker=lambda statistic: tracker))

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.NO_ANGER_BOMB,)) == key


def test_no_conditions_leave_nothing_unmet() -> None:
    """When a death needs no condition, no tooltip key is returned, whatever the Sim."""
    assert death_conditions.unmet_tooltip_key(SimpleNamespace(), ()) is None


def test_first_unmet_condition_gives_the_tooltip() -> None:
    """When two conditions do not hold, the tooltip key of the first one is returned."""
    sim = make_sim(is_outside=False)

    assert death_conditions.unmet_tooltip_key(sim, (death_catalog.OUTDOORS, death_catalog.SWIMMING)) == OUTDOORS_KEY


def test_check_that_raises_counts_as_unmet_and_is_logged(messages: List[str]) -> None:
    """When a check raises, its tooltip key is returned and the traceback is logged."""
    assert death_conditions.unmet_tooltip_key(SimpleNamespace(), (death_catalog.OUTDOORS,)) == OUTDOORS_KEY
    assert "AttributeError" in messages[0]
