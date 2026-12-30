"""The deaths of EP03, City Living."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathMeal


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="pufferfish",
        name_key_id=0xE83BB944,  # DeathMenu_Death_Pufferfish: "Pufferfish"
        category=menu_categories.CITY_LIVING,
        # The one of the death's interactions that runs clean without an object.
        native_interaction_id=132535,  # death_Pufferfish_SeatedAtSurface
        # From the `sim_info` test in the test_globals of the death's tuning, in build 1.130.87.1020.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The death accepts them, but what causes it never happens to them.
        excluded_occults=frozenset((death_catalog.VAMPIRE, death_catalog.MERMAID)),
        required_packs=("EP03",),
        meal=DeathMeal(
            dish_ids=frozenset((133527,)),  # object_Food_PlateChopsticks_CulturalFood_PufferfishNigiri
            commodity_id=135086,  # commodity_Death_Pufferfish
            missing_tooltip_key_id=0x9D59C5DD,  # DeathMenu_Tooltip_Pufferfish
        ),
    ),
)
