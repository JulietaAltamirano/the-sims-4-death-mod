"""The deaths of GP08, Realm of Magic."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="spellcaster_overload",
        name_key_id=0x8F24C2C6,  # DeathMenu_Death_SpellcasterOverload: "Spellcaster overload"
        category=menu_categories.REALM_OF_MAGIC,
        native_interaction_id=216969,  # death_WitchOverload
        # From the `sim_info` test of death_WitchOverload, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # None of the tests of the death asks for the occult; only what causes it is limited to it.
        required_occult=death_catalog.SPELLCASTER,
        required_packs=("GP08",),
    ),
)
