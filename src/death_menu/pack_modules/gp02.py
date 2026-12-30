"""The deaths of GP02, Spa Day."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="steam",
        name_key_id=0x91C75E6E,  # DeathMenu_Death_Steam: "Steam"
        category=menu_categories.SPA_DAY,
        native_interaction_id=119504,  # death_SteamRoom
        # Narrower than the tuning, which allows children too: the ghost trait of this death is for teens and older, and without it the
        # Sim does not become a ghost and the family tree does not show the death.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        # The base game ships this interaction too, so only the pack filter keeps it to GP02.
        required_packs=("GP02",),
    ),
)
