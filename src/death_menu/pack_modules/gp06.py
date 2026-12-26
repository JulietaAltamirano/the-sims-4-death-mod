"""The deaths of GP06, Jungle Adventure."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="poison",
        name_key_id=0xC891A7FE,  # DeathMenu_Death_Poison: "Poison"
        category=menu_categories.JUNGLE_ADVENTURE,
        native_interaction_id=176190,  # death_Poison
        # From the tests of death_Poison, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("GP06",),
    ),
)
