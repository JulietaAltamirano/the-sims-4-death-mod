"""The deaths of EP16, Lovestruck."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathVariant


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="broken_heart",
        name_key_id=0xA32A58EB,  # DeathMenu_Death_BrokenHeart: "Broken heart"
        category=menu_categories.LOVESTRUCK,
        native_interaction_id=377381,  # death_BrokenHeart
        # From the tests of death_BrokenHeart, in the tuning of build 1.130.87.1020.
        ages=frozenset(("YOUNGADULT", "ADULT", "ELDER")),
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        required_packs=("EP16",),
        # death_BrokenHeart is refused after eating shared food alone and sad, and the game then uses death_BrokenHeart_FoodSharing.
        variants=(DeathVariant(death_catalog.HAS_FOOD_SHARING_BUFF, 377382),),
    ),
)
