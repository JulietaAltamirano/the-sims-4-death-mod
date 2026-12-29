"""The deaths of SP16, Tiny Living."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathTarget


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="murphy_bed",
        name_key_id=0xADA4BD6C,  # DeathMenu_Death_MurphyBed: "Murphy bed"
        category=menu_categories.TINY_LIVING,
        # death_MurphyBed_NoLoveseat, which also runs without a bed.
        native_interaction_id=231080,
        # From the tests of the death's tuning, in build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("SP16",),
        target=DeathTarget(
            # The Murphy bed with a love seat and the one without it, in the same tuning.
            object_ids=frozenset((228102, 228687)),
            missing_tooltip_key_id=0x2702970F,  # DeathMenu_Tooltip_MurphyBed
            unusable_state_ids=frozenset((228113,)),  # Open
            # A bed with its love seat enabled runs death_MurphyBed.
            state_variants=((228917, 228326),),
        ),
    ),
)
