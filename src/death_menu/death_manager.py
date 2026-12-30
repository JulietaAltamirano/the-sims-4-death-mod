"""Decide whether a Sim can be given a death, and ask the game to run it."""

import traceback
from typing import Any, Optional

import services
import sims4.resources
from interactions.context import InteractionContext
from interactions.priority import Priority
from interactions.utils.death import get_death_interaction

from death_menu import log


def rejection_reason(*, is_dead: bool, is_ghost: bool, is_dying: bool, is_death_disabled: bool) -> Optional[str]:
    """Return None when the Sim can die, otherwise a short reason for the log."""
    if is_dead:
        return "The Sim is already dead."
    # Ghost status comes from traits, which is_dead does not read, so both are checked.
    if is_ghost:
        return "The Sim is a ghost."
    # Checked so that a second request cannot start while the first death is still running.
    if is_dying:
        return "The Sim is already dying."
    # A trait such as Immortal Wolf makes the game refuse every death, so the option would do nothing.
    if is_death_disabled:
        return "The Sim is not allowed to die."
    return None


def is_dying(sim: Any) -> bool:
    """Return whether the Sim has a death interaction queued or running."""
    return get_death_interaction(sim) is not None


def request_death(sim: Any, native_interaction_id: int, target_object: Any = None) -> bool:
    """Push one of the game's death interactions on the Sim, on the object if any, and return whether the game accepted it."""
    # The game would catch an error too, but only reports it to a logger the player cannot read.
    try:
        sim_info = sim.sim_info
        reason = rejection_reason(
            is_dead=sim_info.is_dead,
            is_ghost=sim_info.is_ghost,
            is_dying=is_dying(sim),
            is_death_disabled=sim_info.is_death_disabled(),
        )
        if reason is not None:
            log.log("Death {} rejected for {!r}: {}".format(native_interaction_id, sim_info, reason))
            return False
        return _push_death(sim, native_interaction_id, target_object)
    except Exception:
        log.log(traceback.format_exc())
        return False


def _push_death(sim: Any, native_interaction_id: int, target_object: Any) -> bool:
    """Push the loaded death interaction the way the game's debug death does, logging why it could not."""
    manager_type = sims4.resources.Types.INTERACTION
    interaction_key = sims4.resources.get_resource_key(native_interaction_id, manager_type)
    interaction = services.get_instance_manager(manager_type).types.get(interaction_key)
    if interaction is None:
        log.log("Death {} not pushed: the interaction is not loaded.".format(native_interaction_id))
        return False

    context = InteractionContext(sim, InteractionContext.SOURCE_PIE_MENU, Priority.Critical)
    result = sim.push_super_affordance(interaction, target_object, context)
    if not result:
        log.log("Death {} not pushed: {}".format(native_interaction_id, result.test_result.reason))
        return False

    log.log("Death {} pushed on {!r}".format(native_interaction_id, sim.sim_info))
    return True
