"""The deaths of EP21, Royalty & Legacy."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathTarget


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="secret_passageway",
        name_key_id=0x77A836B3,  # DeathMenu_Death_SecretPassageway: "Secret passageway"
        category=menu_categories.ROYALTY_AND_LEGACY,
        native_interaction_id=474922,  # death_SecretPassageway_Cuckoo
        # From the tests of death_SecretPassageway_Cuckoo, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP21",),
        target=DeathTarget(
            # object_SecretPassageway, in the same tuning.
            object_ids=frozenset((474326,)),
            missing_tooltip_key_id=0xF3071496,  # DeathMenu_Tooltip_SecretPassageway
            unusable_state_ids=frozenset((475157,)),  # Killing another Sim
        ),
    ),
)
