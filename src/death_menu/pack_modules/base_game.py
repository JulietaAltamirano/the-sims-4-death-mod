"""The deaths of the base game."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="fire",
        name_key_id=0xA089CDF2,  # DeathMenu_Death_Fire: "Fire"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=77372,  # death_Fire
        # From the `sim_info` test in the test_globals of death_Fire, in the tuning of build 1.130.87.1020: babies, infants and
        # toddlers cannot die by fire.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
    ),
    DeathEntry(
        death_id="electrocution",
        name_key_id=0x4568B340,  # DeathMenu_Death_Electrocution: "Electrocution"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=8650,  # death_Electrocution
        # From the `sim_info` test in the test_globals of death_Electrocution, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
    ),
)
