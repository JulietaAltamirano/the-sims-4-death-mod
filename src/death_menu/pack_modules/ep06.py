"""The deaths of EP06, Get Famous."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathTarget


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="denizen_pond",
        name_key_id=0xAA53D71E,  # DeathMenu_Death_DenizenPond: "Denizen pond"
        category=menu_categories.GET_FAMOUS,
        native_interaction_id=199283,  # death_DenizenDrown
        # From the tests of the death's tuning, in build 1.130.87.1020.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The tests of the death refuse vampires; mermaids are never drowned by it.
        excluded_occults=frozenset((death_catalog.VAMPIRE, death_catalog.MERMAID)),
        required_packs=("EP06",),
        target=DeathTarget(
            # The denizen pond, in the same tuning.
            object_ids=frozenset((192062,)),
            missing_tooltip_key_id=0x913B12E9,  # DeathMenu_Tooltip_DenizenPond
        ),
    ),
)
