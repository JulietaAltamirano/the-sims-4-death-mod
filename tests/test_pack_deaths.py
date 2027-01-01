import pytest

from death_menu import death_catalog
from death_menu import death_variants
from death_menu import menu_categories
from death_menu import pack_modules


# The root and the categories directly under it; every other one is the category of a pack.
MAIN_CATEGORIES = (
    menu_categories.ROOT, menu_categories.ACCIDENTS, menu_categories.EMOTIONAL, menu_categories.NATURAL,
    menu_categories.PACK_SPECIFIC,
)

TEEN_AND_OLDER = frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER"))
ELDER_ONLY = frozenset(("ELDER",))
CHILD_AND_OLDER = TEEN_AND_OLDER | {"CHILD"}
ADULTS = frozenset(("YOUNGADULT", "ADULT", "ELDER"))
NO_CONDITIONS = ()
OUT_OF_WATER = (death_catalog.OUT_OF_WATER,)
TEMPERATURE = (death_catalog.OUT_OF_WATER, death_catalog.NO_ADVENTURE_AWAITS)
TEEN_OR_PRANKSTER = (death_catalog.TEEN_OR_PRANKSTER,)

# Death id, name key, category, native interaction, ages, packs and conditions, as the TS4M-33 and TS4M-34 analyses define them.
PACK_DEATHS = (
    ("pufferfish", 0xE83BB944, menu_categories.CITY_LIVING, 132535, CHILD_AND_OLDER, ("EP03",), NO_CONDITIONS),
    ("lightning", 0x31754570, menu_categories.SEASONS, 186301, TEEN_AND_OLDER, ("EP05",), NO_CONDITIONS),
    ("death_flower", 0x43D223F5, menu_categories.SEASONS, 190745, ELDER_ONLY, ("EP05",), NO_CONDITIONS),
    ("overheating", 0x782ABFEA, menu_categories.SEASONS, 183022, CHILD_AND_OLDER, ("EP05",), TEMPERATURE),
    ("freezing", 0x70533E2E, menu_categories.SEASONS, 182162, CHILD_AND_OLDER, ("EP05",), TEMPERATURE),
    ("flies", 0x797374D9, menu_categories.ECO_LIFESTYLE, 231091, TEEN_AND_OLDER, ("EP09",), NO_CONDITIONS),
    ("falling", 0x727E4D7B, menu_categories.SNOWY_ESCAPE, 250185, TEEN_AND_OLDER, ("EP10",), NO_CONDITIONS),
    ("killer_chicken", 0xD81DF260, menu_categories.COTTAGE_LIVING, 267938, TEEN_AND_OLDER, ("EP11",), NO_CONDITIONS),
    ("killer_rabbit", 0x7410FB43, menu_categories.COTTAGE_LIVING, 259990, TEEN_AND_OLDER, ("EP11",), NO_CONDITIONS),
    ("stink_capsule", 0x18C492A6, menu_categories.HIGH_SCHOOL_YEARS, 284361, TEEN_AND_OLDER, ("EP12",), TEEN_OR_PRANKSTER),
    ("urban_myth", 0x08C7CA0C, menu_categories.HIGH_SCHOOL_YEARS, 284362, TEEN_AND_OLDER, ("EP12",), TEEN_OR_PRANKSTER),
    ("mold", 0x512BBCAA, menu_categories.FOR_RENT, 343783, TEEN_AND_OLDER, ("EP15",), NO_CONDITIONS),
    ("broken_heart", 0xA32A58EB, menu_categories.LOVESTRUCK, 377381, ADULTS, ("EP16",), NO_CONDITIONS),
    ("steam", 0x91C75E6E, menu_categories.SPA_DAY, 119504, TEEN_AND_OLDER, ("GP02",), NO_CONDITIONS),
    ("poison", 0xC891A7FE, menu_categories.JUNGLE_ADVENTURE, 176190, TEEN_AND_OLDER, ("GP06",), NO_CONDITIONS),
    ("rodent_fever", 0x2644A0E2, menu_categories.MY_FIRST_PET, 181916, TEEN_AND_OLDER, ("SP14",), OUT_OF_WATER),
    ("denizen_pond", 0xAA53D71E, menu_categories.GET_FAMOUS, 199283, CHILD_AND_OLDER, ("EP06",), NO_CONDITIONS),
    ("crow", 0x5B7D6743, menu_categories.LIFE_AND_DEATH, 375454, TEEN_AND_OLDER, ("EP17",), NO_CONDITIONS),
    ("secret_passageway", 0x77A836B3, menu_categories.ROYALTY_AND_LEGACY, 474922, TEEN_AND_OLDER, ("EP21",), NO_CONDITIONS),
    ("mother_plant", 0xB8B4A1BE, menu_categories.STRANGERVILLE, 204098, TEEN_AND_OLDER, ("GP07",), NO_CONDITIONS),
    ("murphy_bed", 0xADA4BD6C, menu_categories.TINY_LIVING, 231080, TEEN_AND_OLDER, ("SP16",), NO_CONDITIONS),
    ("sun", 0x612FF60C, menu_categories.VAMPIRES, 151542, TEEN_AND_OLDER, ("GP04",), OUT_OF_WATER),
    ("spellcaster_overload", 0x8F24C2C6, menu_categories.REALM_OF_MAGIC, 216969, TEEN_AND_OLDER, ("GP08",), NO_CONDITIONS),
    ("emotional_starvation", 0x2478F413, menu_categories.ENCHANTED_BY_NATURE, 444409, TEEN_AND_OLDER, ("EP19",),
     (death_catalog.NOT_SWIMMING, death_catalog.NO_MUNDANE_CALLING)),
)

# The object each death with one happens on, as the TS4M-100 analysis defines them.
PACK_TARGETS = {
    "denizen_pond": death_catalog.DeathTarget(frozenset({192062}), 0x913B12E9),
    "crow": death_catalog.DeathTarget(frozenset({382820, 421273}), 0x461B0D96, frozenset({381843})),
    "secret_passageway": death_catalog.DeathTarget(frozenset({474326}), 0xF3071496, frozenset({475157})),
    "mother_plant": death_catalog.DeathTarget(frozenset({201744}), 0xCF864201, frozenset({204485, 204713, 204718})),
    "murphy_bed": death_catalog.DeathTarget(
        frozenset({228102, 228687}), 0x2702970F, frozenset({228113}), state_variants=((228917, 228326),)
    ),
}


def pack_entries() -> dict:
    """Return the listed entries that need a pack, by death id."""
    return {entry.death_id: entry for entry in pack_modules.load_entries() if entry.required_packs}


@pytest.mark.parametrize(
    "death_id, name_key_id, category, interaction_id, ages, required_packs, conditions",
    PACK_DEATHS,
    ids=[death[0] for death in PACK_DEATHS],
)
def test_pack_death_matches_the_game_tuning(
    death_id: str, name_key_id: int, category: str, interaction_id: int, ages: frozenset, required_packs: tuple, conditions: tuple
) -> None:
    """When the entries are read, each pack death has its name, category, interaction, ages, packs and conditions."""
    entry = pack_entries()[death_id]

    assert (entry.name_key_id, entry.category, entry.native_interaction_id) == (name_key_id, category, interaction_id)
    assert (entry.ages, entry.required_packs, entry.conditions) == (ages, required_packs, conditions)


def test_pack_deaths_with_an_object_have_their_target() -> None:
    """When the entries are read, each pack death that happens with an object names it, and no other has a target."""
    targets = {death_id: entry.target for death_id, entry in pack_entries().items() if entry.target is not None}

    assert targets == PACK_TARGETS


def test_only_the_pufferfish_is_caused_by_a_meal() -> None:
    """When the entries are read, the pufferfish death names its dish and its commodity, and no other death has a meal."""
    meals = {death_id: entry.meal for death_id, entry in pack_entries().items() if entry.meal is not None}

    assert meals == {"pufferfish": death_catalog.DeathMeal(frozenset({133527}), 135086, 0x9D59C5DD)}


def test_broken_heart_has_the_food_sharing_variant() -> None:
    """When the entries are read, broken heart runs the food-sharing interaction for a Sim with that buff, and no other has variants."""
    variants = {death_id: entry.variants for death_id, entry in pack_entries().items() if entry.variants}

    assert variants == {"broken_heart": (death_catalog.DeathVariant(death_catalog.HAS_FOOD_SHARING_BUFF, 377382),)}


def test_no_pack_death_is_missing_from_the_expected_ones() -> None:
    """When the entries that need a pack are read, they are exactly the expected pack deaths."""
    assert set(pack_entries()) == {death[0] for death in PACK_DEATHS}


def test_only_pack_deaths_are_in_pack_categories() -> None:
    """When the entries are read, one is in a pack category if and only if it needs a pack."""
    for entry in pack_modules.load_entries():
        assert bool(entry.required_packs) == (entry.category not in MAIN_CATEGORIES), entry.death_id


@pytest.mark.parametrize(
    "bed, has_love_seat, expected", [("bed", True, 228326), ("bed", False, 231080), (None, False, 231080)],
    ids=["with_love_seat", "without_love_seat", "no_bed"],
)
def test_murphy_bed_runs_the_death_that_fits_the_bed(
    monkeypatch: pytest.MonkeyPatch, bed: object, has_love_seat: bool, expected: int
) -> None:
    """When the Murphy bed death is picked, the love seat bed runs its own death; the other one, or no bed, the one without it."""
    monkeypatch.setattr(death_variants.death_targets, "has_state", lambda *_: has_love_seat)

    assert death_variants.interaction_id_for(None, pack_entries()["murphy_bed"], bed) == expected
