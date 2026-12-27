"""The deaths of SP14, My First Pet."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="rodent_fever",
        name_key_id=0x2644A0E2,  # DeathMenu_Death_RabidRodentFever: "Rabid rodent fever"
        category=menu_categories.MY_FIRST_PET,
        native_interaction_id=181916,  # death_RodentDisease
        # From the tests of death_RodentDisease, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("SP14",),
        # death_RodentDisease requires the Sim not to be in swimmable water.
        conditions=(death_catalog.OUT_OF_WATER,),
    ),
)
