"""The deaths of GP07, StrangerVille."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathTarget


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="mother_plant",
        name_key_id=0xB8B4A1BE,  # DeathMenu_Death_MotherPlant: "Mother Plant"
        category=menu_categories.STRANGERVILLE,
        native_interaction_id=204098,  # death_MotherPlant
        # From the tests of death_MotherPlant, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("GP07",),
        target=DeathTarget(
            # The Mother Plant, in the same tuning.
            object_ids=frozenset((201744,)),
            missing_tooltip_key_id=0xCF864201,  # DeathMenu_Tooltip_MotherPlant
            unusable_state_ids=frozenset((
                204485,  # Dead
                204713,  # Enraged
                204718,  # Fighting
            )),
        ),
    ),
)
