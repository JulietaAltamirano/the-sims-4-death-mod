"""The deaths of EP05, Seasons."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="lightning",
        name_key_id=0x31754570,  # DeathMenu_Death_Lightning: "Lightning"
        category=menu_categories.SEASONS,
        native_interaction_id=186301,  # death_Electrocution_Lightning
        # From the tests of death_Electrocution_Lightning, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The base game ships this interaction too, so only the pack filter keeps it to EP05.
        required_packs=("EP05",),
    ),
    DeathEntry(
        death_id="death_flower",
        name_key_id=0x43D223F5,  # DeathMenu_Death_DeathFlower: "Death flower"
        category=menu_categories.SEASONS,
        native_interaction_id=190745,  # death_ElderExhaustion_DeathFlower
        # Narrower than the tuning, which allows teens and older: the ghost trait of this death is only for elders, and without it the
        # Sim does not become a ghost and the family tree does not show the death.
        ages=frozenset(("ELDER",)),
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        required_packs=("EP05",),
    ),
    DeathEntry(
        death_id="overheating",
        name_key_id=0x782ABFEA,  # DeathMenu_Death_Overheating: "Overheating"
        category=menu_categories.SEASONS,
        native_interaction_id=183022,  # death_Overheat
        # From the tests of death_Overheat, in the tuning of build 1.130.87.1020.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The death accepts them, but what causes it never happens to them.
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        required_packs=("EP05",),
        # death_Overheat requires the Sim not to be in swimmable water. It also requires it to be awake,
        # which needs no condition: the menu is not offered on a sleeping Sim.
        conditions=(death_catalog.OUT_OF_WATER, death_catalog.NO_ADVENTURE_AWAITS),
    ),
    DeathEntry(
        death_id="freezing",
        name_key_id=0x70533E2E,  # DeathMenu_Death_Freezing: "Freezing"
        category=menu_categories.SEASONS,
        native_interaction_id=182162,  # death_Frozen
        # From the tests of death_Frozen, in the tuning of build 1.130.87.1020.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The death accepts them, but what causes it never happens to them.
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        # The base game ships this interaction too, so only the pack filter keeps it to EP05.
        required_packs=("EP05",),
        # death_Frozen requires the Sim not to be in swimmable water. It also requires it to be awake,
        # which needs no condition: the menu is not offered on a sleeping Sim.
        conditions=(death_catalog.OUT_OF_WATER, death_catalog.NO_ADVENTURE_AWAITS),
    ),
)
