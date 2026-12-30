"""The deaths of EP12, High School Years."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="stink_capsule",
        name_key_id=0x18C492A6,  # DeathMenu_Death_StinkCapsule: "Stink capsule"
        category=menu_categories.HIGH_SCHOOL_YEARS,
        native_interaction_id=284361,  # death_StinkBomb
        # From the tests of death_StinkBomb, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP12",),
        # Narrower than death_StinkBomb: the game only starts the prank behind it for teens and Authentic Pranksters.
        conditions=(death_catalog.TEEN_OR_PRANKSTER,),
    ),
    DeathEntry(
        death_id="urban_myth",
        name_key_id=0x08C7CA0C,  # DeathMenu_Death_UrbanMyth: "Urban myth"
        category=menu_categories.HIGH_SCHOOL_YEARS,
        native_interaction_id=284362,  # death_UrbanMyth
        # From the tests of death_UrbanMyth, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The death accepts vampires, but the prank that leads to it never gives them its buff.
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        required_packs=("EP12",),
        # Narrower than death_UrbanMyth: the game only starts the prank behind it for teens and Authentic Pranksters.
        conditions=(death_catalog.TEEN_OR_PRANKSTER,),
    ),
)
