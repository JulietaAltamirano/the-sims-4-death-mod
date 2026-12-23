"""Decide which deaths a Sim of a given age can have."""

from typing import Iterable, Tuple

from death_menu.death_catalog import DeathEntry


def entries_for_age(entries: Iterable[DeathEntry], age_name: str) -> Tuple[DeathEntry, ...]:
    """Return, in their order, the entries that allow the age with the given `Age` member name."""
    # An age the catalog does not list, such as one added by a patch, gets no deaths until an entry names it.
    return tuple(entry for entry in entries if age_name in entry.ages)
