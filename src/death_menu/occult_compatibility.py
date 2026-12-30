"""Decide which deaths a Sim's occult allows, the only place that knows the trait ids of the occults."""

import traceback
from typing import Any, Dict, FrozenSet, Iterable, Tuple

import sims4.resources

from death_menu import death_catalog
from death_menu import log
from death_menu import tuning_lookup
from death_menu.death_catalog import DeathEntry


# Checked by trait and not by OccultType, which has no servos, PlantSims or Potion of Immortality.
OCCULT_TRAIT_IDS: Dict[str, int] = {
    death_catalog.VAMPIRE: 149527,
    death_catalog.MERMAID: 199043,
    death_catalog.SPELLCASTER: 213050,
    death_catalog.WEREWOLF: 276221,  # The one that death_Anger tests.
    death_catalog.FAIRY: 433287,
    death_catalog.SERVO: 218444,
    death_catalog.PLANT_SIM: 162668,
    death_catalog.POTION_OF_IMMORTALITY: 214389,
}


def occults_of(sim_info: Any) -> FrozenSet[str]:
    """Return the names of the occults whose trait the Sim has, or none when they cannot be read."""
    try:
        traits = (
            (name, tuning_lookup.loaded_tuning(sims4.resources.Types.TRAIT, trait_id))
            for name, trait_id in OCCULT_TRAIT_IDS.items()
        )
        # The traits of a pack are not loaded without it.
        return frozenset(name for name, trait in traits if trait is not None and sim_info.has_trait(trait))
    except Exception:
        # The deaths stay offered: the game still refuses the ones it does not allow.
        log.log(traceback.format_exc())
        return frozenset()


def entries_for_occults(entries: Iterable[DeathEntry], occults: FrozenSet[str]) -> Tuple[DeathEntry, ...]:
    """Return, in their order, the entries that the given occults can have."""
    # Servos have none of the deaths, so they do not see the menu.
    if death_catalog.SERVO in occults:
        return ()
    return tuple(
        entry
        for entry in entries
        if not entry.excluded_occults & occults and (entry.required_occult is None or entry.required_occult in occults)
    )
