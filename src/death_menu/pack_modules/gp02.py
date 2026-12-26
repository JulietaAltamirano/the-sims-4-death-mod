"""The deaths of GP02, Spa Day."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="steam",
        name_key_id=0x91C75E6E,  # DeathMenu_Death_Steam: "Steam"
        category=menu_categories.SPA_DAY,
        native_interaction_id=119504,  # death_SteamRoom
        # From the tests of death_SteamRoom, in the tuning of build 1.130.87.1020.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The base game ships this interaction too, so only the pack filter keeps it to GP02.
        required_packs=("GP02",),
    ),
)
