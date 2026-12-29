"""Choose the interaction of a death whose Sim or object needs another one."""

import traceback
from typing import Any, Callable, Dict, Optional

import services
import sims4.resources
from routing import SurfaceType

from death_menu import death_catalog
from death_menu import death_targets
from death_menu import log
from death_menu import tuning_lookup


# region_Destination_Jungle of GP06, where death_Electrocution is refused, in the tuning of build 1.130.87.1020.
JUNGLE_REGION_ID = 173593
# buff_Death_BrokenHeart_DepressedFoodSharing of EP16, with which death_BrokenHeart is refused, in the same tuning.
FOOD_SHARING_BUFF_ID = 381333


def _is_in_ocean(sim: Any) -> bool:
    """Check what the game's own swim_in_ocean test checks."""
    # A pool uses the same surface type, so the pool flag tells them apart.
    return sim.routing_surface.type == SurfaceType.SURFACETYPE_POOL and not sim.in_pool


def _is_in_jungle(sim: Any) -> bool:
    """Check that the current lot is in the jungle region."""
    region = tuning_lookup.loaded_tuning(sims4.resources.Types.REGION, JUNGLE_REGION_ID)
    # Without the pack the region is not loaded, and a lot with no region must not match that.
    return region is not None and services.current_region() is region


def _has_food_sharing_buff(sim: Any) -> bool:
    """Check that the Sim has the buff for eating shared food alone and sad."""
    buff = tuning_lookup.loaded_tuning(sims4.resources.Types.BUFF, FOOD_SHARING_BUFF_ID)
    return buff is not None and bool(sim.has_buff(buff))


SITUATION_CHECKS: Dict[str, Callable[[Any], bool]] = {
    death_catalog.IN_OCEAN: _is_in_ocean,
    death_catalog.IN_JUNGLE: _is_in_jungle,
    death_catalog.HAS_FOOD_SHARING_BUFF: _has_food_sharing_buff,
}


def interaction_id_for(sim: Any, entry: death_catalog.DeathEntry, target_object: Any = None) -> int:
    """Return the interaction that the found object or the Sim's situation calls for, or else the entry's own."""
    object_interaction_id = _object_interaction_id(entry, target_object)
    if object_interaction_id is not None:
        return object_interaction_id
    for variant in entry.variants:
        try:
            if SITUATION_CHECKS[variant.situation](sim):
                return variant.native_interaction_id
        except Exception:
            # The game still tests the entry's own interaction, so running it is safe.
            log.log(traceback.format_exc())
            break
    return entry.native_interaction_id


def _object_interaction_id(entry: death_catalog.DeathEntry, target_object: Any) -> Optional[int]:
    """Return the interaction of the first state variant that the found object is in, or None when there is none."""
    if target_object is None or entry.target is None:
        return None
    for state_id, interaction_id in entry.target.state_variants:
        try:
            if death_targets.has_state(target_object, state_id):
                return interaction_id
        except Exception:
            # The death still runs with the entry's own interaction.
            log.log(traceback.format_exc())
    return None
