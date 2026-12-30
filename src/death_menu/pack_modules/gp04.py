"""The deaths of GP04, Vampires."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="sun",
        name_key_id=0x612FF60C,  # DeathMenu_Death_Sun: "Sun"
        category=menu_categories.VAMPIRES,
        native_interaction_id=151542,  # death_Vampire_Sun
        # Narrower than the tuning, which allows children too: the ghost trait of this death is for teens and older.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # None of the tests of the death asks for the occult; only what causes it is limited to it.
        required_occult=death_catalog.VAMPIRE,
        required_packs=("GP04",),
        # death_Vampire_Sun is refused in the water.
        conditions=(death_catalog.OUT_OF_WATER,),
    ),
)
