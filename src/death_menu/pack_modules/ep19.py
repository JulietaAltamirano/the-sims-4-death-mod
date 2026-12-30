"""The deaths of EP19, Enchanted by Nature."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="emotional_starvation",
        name_key_id=0x2478F413,  # DeathMenu_Death_EmotionalStarvation: "Emotional starvation"
        category=menu_categories.ENCHANTED_BY_NATURE,
        native_interaction_id=444409,  # death_EmotionalStarvation
        # From the `sim_info` test of death_EmotionalStarvation, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # None of the tests of the death asks for the occult; only what causes it is limited to it.
        required_occult=death_catalog.FAIRY,
        required_packs=("EP19",),
        # death_EmotionalStarvation is refused while swimming or on a water scooter, and with the Mundane Calling moodlet.
        conditions=(death_catalog.NOT_SWIMMING, death_catalog.NO_MUNDANE_CALLING),
    ),
)
