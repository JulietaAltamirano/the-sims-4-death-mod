"""The deaths of EP11, Cottage Living."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="killer_chicken",
        name_key_id=0xD81DF260,  # DeathMenu_Death_KillerChicken: "Killer chicken"
        category=menu_categories.COTTAGE_LIVING,
        native_interaction_id=267938,  # death_AnimalObjects_Chicken_DeadOnGround
        # From the tests of death_AnimalObjects_Chicken_DeadOnGround, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP11",),
    ),
    DeathEntry(
        death_id="killer_rabbit",
        name_key_id=0x7410FB43,  # DeathMenu_Death_KillerRabbit: "Killer rabbit"
        category=menu_categories.COTTAGE_LIVING,
        native_interaction_id=259990,  # death_AnimalObjects_KillerRabbit_debug
        # From the tests of death_AnimalObjects_KillerRabbit_debug, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP11",),
    ),
)
