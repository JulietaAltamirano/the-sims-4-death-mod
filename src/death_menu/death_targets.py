"""Find the object that a death happens with, the only place that looks for objects on the lot."""

import traceback
from typing import Any, List, Optional, Tuple

import services
import sims4.resources

from death_menu import death_catalog
from death_menu import log
from death_menu import tuning_lookup


def find_target(sim: Any, target: death_catalog.DeathTarget) -> Optional[Any]:
    """Return the closest object that the Sim can use for the death, or None when there is none."""
    try:
        for candidate in _closest_first(sim, target):
            try:
                if _is_usable(sim, candidate, target):
                    return candidate
            except Exception:
                # One broken object must not hide the others.
                log.log(traceback.format_exc())
    except Exception:
        log.log(traceback.format_exc())
    return None


def _closest_first(sim: Any, target: death_catalog.DeathTarget) -> List[Any]:
    """Return the objects the death can run on, from the closest to the Sim to the farthest."""
    candidates: List[Tuple[float, Any]] = []
    for candidate in services.object_manager().valid_objects():
        try:
            if candidate.guid64 in target.object_ids:
                candidates.append(((candidate.position - sim.position).magnitude_squared(), candidate))
        except Exception:
            log.log(traceback.format_exc())
    # Sorted by the distance alone, because objects cannot be compared to break a tie.
    return [candidate for _, candidate in sorted(candidates, key=lambda pair: pair[0])]


def _is_usable(sim: Any, candidate: Any, target: death_catalog.DeathTarget) -> bool:
    """Check that the object is on the lot, placed, free, in a usable state and reachable."""
    if not candidate.is_on_active_lot() or candidate.is_in_inventory() or candidate.self_or_part_in_use:
        return False
    if any(_has_state(candidate, state_id) for state_id in target.unusable_state_ids):
        return False
    # Last because it is the expensive check.
    return bool(candidate.is_connected(sim))


def _has_state(candidate: Any, state_id: int) -> bool:
    """Check that the object is in the state value with the id."""
    state_value = tuning_lookup.loaded_tuning(sims4.resources.Types.OBJECT_STATE, state_id)
    # A state that is not loaded is one that no object can be in.
    return state_value is not None and bool(candidate.state_value_active(state_value))
