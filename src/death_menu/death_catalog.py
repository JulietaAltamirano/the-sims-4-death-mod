"""The deaths the mod can offer, described as data that does not depend on the game."""

import traceback
from dataclasses import dataclass
from typing import FrozenSet, Iterable, List, Optional, Set, Tuple

from death_menu import log
from death_menu import menu_categories


# The member names of the game's `Age` enum, copied so that the catalog never imports the game.
AGE_NAMES: FrozenSet[str] = frozenset(
    ("BABY", "INFANT", "TODDLER", "CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")
)

# Ids of the extra checks that an entry may name. The checks themselves read the game, so they live in death_conditions.
SWIMMING = "swimming"
NOT_SWIMMING = "not_swimming"
OUTDOORS = "outdoors"
OUT_OF_WATER = "out_of_water"
TEEN_OR_PRANKSTER = "teen_or_prankster"
DRAINED = "drained"
VAMPIRE_IN_OCEAN = "vampire_in_ocean"
NO_MUNDANE_CALLING = "no_mundane_calling"
NO_CRINGE = "no_cringe"
NO_SHADY = "no_shady"
NO_SHOCKED_GIGGLES = "no_shocked_giggles"
NO_WEREBIES = "no_werebies"
NO_ANGER_BOMB = "no_anger_bomb"
NO_ADVENTURE_AWAITS = "no_adventure_awaits"
KNOWN_CONDITIONS: FrozenSet[str] = frozenset((
    SWIMMING,
    NOT_SWIMMING,
    OUTDOORS,
    OUT_OF_WATER,
    TEEN_OR_PRANKSTER,
    DRAINED,
    VAMPIRE_IN_OCEAN,
    NO_MUNDANE_CALLING,
    NO_CRINGE,
    NO_SHADY,
    NO_SHOCKED_GIGGLES,
    NO_WEREBIES,
    NO_ANGER_BOMB,
    NO_ADVENTURE_AWAITS,
))

# Ids of the situations that a variant may name. Their checks live in death_variants.
IN_OCEAN = "in_ocean"
IN_JUNGLE = "in_jungle"
HAS_FOOD_SHARING_BUFF = "has_food_sharing_buff"
KNOWN_SITUATIONS: FrozenSet[str] = frozenset((IN_OCEAN, IN_JUNGLE, HAS_FOOD_SHARING_BUFF))

# Names of the occults that an entry may exclude or require. Their traits are read by occult_compatibility. Servos, PlantSims and the
# Potion of Immortality are not occults, but the game refuses deaths to them the same way.
VAMPIRE = "vampire"
MERMAID = "mermaid"
SPELLCASTER = "spellcaster"
WEREWOLF = "werewolf"
FAIRY = "fairy"
SERVO = "servo"
PLANT_SIM = "plant_sim"
POTION_OF_IMMORTALITY = "potion_of_immortality"
KNOWN_OCCULTS: FrozenSet[str] = frozenset(
    (VAMPIRE, MERMAID, SPELLCASTER, WEREWOLF, FAIRY, SERVO, PLANT_SIM, POTION_OF_IMMORTALITY)
)

# Set when the load-complete callback runs, so that the menu reads one catalog instead of rebuilding it for every Sim.
_active_catalog: Tuple["DeathEntry", ...] = ()


# Class responsibility: Name the interaction that replaces a death's own one in a given situation.
@dataclass(frozen=True)
class DeathVariant:
    situation: str
    native_interaction_id: int


# Class responsibility: Describe the object that a death happens with.
@dataclass(frozen=True)
class DeathTarget:
    # Every object definition that the death can run on.
    object_ids: FrozenSet[int]
    # Says what to place on the lot when there is no usable object.
    missing_tooltip_key_id: int
    # An object in any of these state values cannot be used.
    unusable_state_ids: FrozenSet[int] = frozenset()
    # Whether the death is refused without the object, instead of running without its animation.
    is_required: bool = False
    # An object that is not in this state value cannot be used.
    required_state_id: Optional[int] = None
    # Says what is wrong when the only objects that could be used are not in the required state.
    wrong_state_tooltip_key_id: Optional[int] = None
    # Pairs of state value and interaction: the first state the found object is in replaces the entry's interaction.
    state_variants: Tuple[Tuple[int, int], ...] = ()


# Class responsibility: Describe the meal that a death happens at the end of.
@dataclass(frozen=True)
class DeathMeal:
    # Every dish that can cause the death when a Sim eats it.
    dish_ids: FrozenSet[int]
    # The commodity whose lowest value makes the game start the death when the meal ends.
    commodity_id: int
    # Says what the Sim must be eating.
    missing_tooltip_key_id: int


# Class responsibility: Describe one death: how the menu shows it, how the game runs it and who can have it.
@dataclass(frozen=True)
class DeathEntry:
    # Unique and stable, used in logs and tests.
    death_id: str
    name_key_id: int
    # One of the constants of menu_categories; plain text because the game replaces the standard `enum` module.
    category: str
    native_interaction_id: int
    ages: FrozenSet[str]
    # Every one of them is needed, unlike the game's own `required_packs`, which is satisfied by any of them.
    required_packs: Tuple[str, ...] = ()
    # An exclusion list, so that an occult added by a patch is not blocked by mistake.
    excluded_occults: FrozenSet[str] = frozenset()
    # Only Sims of this occult see the death; None for a death that does not depend on one.
    required_occult: Optional[str] = None
    conditions: Tuple[str, ...] = ()
    # Whether the death's tuning has testSet_PregnantDisallow, which refuses it from the first trimester on.
    blocked_by_pregnancy: bool = True
    # The first one whose situation holds replaces native_interaction_id.
    variants: Tuple[DeathVariant, ...] = ()
    # None for a death that happens without an object.
    target: Optional[DeathTarget] = None
    # None for a death that no meal causes.
    meal: Optional[DeathMeal] = None


def build_catalog(entries: Iterable[DeathEntry]) -> Tuple[DeathEntry, ...]:
    """Keep the valid entries in their order, logging each one that is dropped and why."""
    catalog: List[DeathEntry] = []
    used_ids: Set[str] = set()
    used_name_keys: Set[int] = set()
    for entry in entries:
        # A bad entry must not take the whole menu down, and the player cannot read the game's own errors.
        try:
            reason = _invalid_reason(entry, used_ids, used_name_keys)
        except Exception:
            # A value of the wrong type makes the checks raise, and the entry may not even have an id to name it by.
            reason = traceback.format_exc()
        if reason is not None:
            log.log("Death {!r} dropped from the catalog: {}".format(getattr(entry, "death_id", entry), reason))
            continue
        used_ids.add(entry.death_id)
        used_name_keys.add(entry.name_key_id)
        catalog.append(entry)
    return tuple(catalog)


def _invalid_reason(entry: DeathEntry, used_ids: Set[str], used_name_keys: Set[int]) -> Optional[str]:
    """Return why an entry cannot be in the catalog, or None when it can."""
    if entry.death_id in used_ids:
        return "its id is already used"
    if entry.name_key_id in used_name_keys:
        return "its name key {:#x} is already used".format(entry.name_key_id)
    # Pack deaths go in the category of their pack, so Pack-specific holds only categories.
    parent_categories = (menu_categories.ROOT, menu_categories.PACK_SPECIFIC)
    if entry.category in parent_categories or entry.category not in menu_categories.CATEGORY_IDS:
        return "its category {!r} is not one that holds deaths".format(entry.category)
    if not entry.ages:
        return "it has no ages"
    if not entry.ages <= AGE_NAMES:
        return "unknown ages: {}".format(", ".join(sorted(entry.ages - AGE_NAMES)))
    named_occults = entry.excluded_occults if entry.required_occult is None else entry.excluded_occults | {entry.required_occult}
    if not named_occults <= KNOWN_OCCULTS:
        return "unknown occults: {}".format(", ".join(sorted(named_occults - KNOWN_OCCULTS)))
    unknown_conditions = [condition for condition in entry.conditions if condition not in KNOWN_CONDITIONS]
    if unknown_conditions:
        return "unknown conditions: {}".format(", ".join(unknown_conditions))
    unknown_situations = [variant.situation for variant in entry.variants if variant.situation not in KNOWN_SITUATIONS]
    if unknown_situations:
        return "unknown situations: {}".format(", ".join(unknown_situations))
    if entry.target is not None and not entry.target.object_ids:
        return "its target has no object ids"
    if entry.meal is not None and not entry.meal.dish_ids:
        return "its meal has no dish ids"
    return None


def load(entries: Iterable[DeathEntry]) -> None:
    """Build the catalog from the entries and keep it as the one the menu offers."""
    global _active_catalog
    # Replaced as a whole, so that running the load again, as the game does when a pack is hot-loaded, never duplicates entries.
    _active_catalog = build_catalog(entries)


def active_entries() -> Tuple[DeathEntry, ...]:
    """Return the loaded catalog, which is empty until the first load."""
    return _active_catalog
