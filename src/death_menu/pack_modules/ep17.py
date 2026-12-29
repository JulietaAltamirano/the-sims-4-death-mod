"""The deaths of EP17, Life & Death."""

from typing import Tuple

from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathTarget


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="crow",
        name_key_id=0x5B7D6743,  # DeathMenu_Death_Crow: "Crow"
        category=menu_categories.LIFE_AND_DEATH,
        native_interaction_id=375454,  # death_PetCrow
        # From the tests of death_PetCrow, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        required_packs=("EP17",),
        target=DeathTarget(
            # animalObject_PetCrow and animalObject_PetCrow_World, in the same tuning.
            object_ids=frozenset((382820, 421273)),
            missing_tooltip_key_id=0x461B0D96,  # DeathMenu_Tooltip_Crow
            unusable_state_ids=frozenset((381843,)),  # Asleep
        ),
    ),
)
