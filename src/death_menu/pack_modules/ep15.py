"""The deaths of EP15, For Rent."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="mold",
        name_key_id=0x512BBCAA,  # DeathMenu_Death_Mold: "Mold"
        category=menu_categories.FOR_RENT,
        native_interaction_id=343783,  # death_MoldSystem
        # From the tests of death_MoldSystem, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The death accepts them, but what causes it never happens to them.
        excluded_occults=frozenset((death_catalog.VAMPIRE, death_catalog.PLANT_SIM)),
        required_packs=("EP15",),
    ),
)
