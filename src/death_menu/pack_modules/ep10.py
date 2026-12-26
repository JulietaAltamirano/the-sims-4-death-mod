"""The deaths of EP10, Snowy Escape."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="falling",
        name_key_id=0x727E4D7B,  # DeathMenu_Death_Falling: "Climbing fall"
        category=menu_categories.SNOWY_ESCAPE,
        native_interaction_id=250185,  # death_ClimbingRoute
        # From the tests of death_ClimbingRoute, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP10",),
    ),
)
