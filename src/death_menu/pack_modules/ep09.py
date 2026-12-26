"""The deaths of EP09, Eco Lifestyle."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="flies",
        name_key_id=0x797374D9,  # DeathMenu_Death_Flies: "Flies"
        category=menu_categories.ECO_LIFESTYLE,
        native_interaction_id=231091,  # death_Flies
        # From the tests of death_Flies, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP09",),
    ),
)
