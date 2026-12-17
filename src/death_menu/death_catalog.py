"""The deaths the mod can offer, described as data that does not depend on the game."""

from dataclasses import dataclass
from typing import FrozenSet, Tuple


# The member names of the game's `Age` enum, copied so that the catalog never imports the game.
AGE_NAMES: FrozenSet[str] = frozenset(
    ("BABY", "INFANT", "TODDLER", "CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")
)


# Class responsibility: Describe one death: how the menu shows it, how the game runs it and who can have it.
@dataclass(frozen=True)
class DeathEntry:
    # Unique and stable, used in logs and tests.
    death_id: str
    name_key_id: int
    # One of the constants of menu_categories; plain text because the game replaces the standard `enum` module.
    category: str
    native_interaction_id: int
    ages: FrozenSet[str]
    required_packs: Tuple[str, ...] = ()
    # An exclusion list, so that an occult added by a patch is not blocked by mistake.
    excluded_occults: FrozenSet[str] = frozenset()
    conditions: Tuple[str, ...] = ()
