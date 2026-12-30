"""Decide whether a Sim can be given a death, and ask the game to run it."""

import traceback
from typing import Any, Optional

import sims4.resources
from interactions.context import InteractionContext
from interactions.priority import Priority
from interactions.utils.death import get_death_interaction

from death_menu import log
from death_menu import tuning_lookup


# buff_Death_WontDoDeathInteractions, which the roles of an eviction give and every death refuses, in the tuning of build 1.130.87.1020.
NO_DEATHS_BUFF_ID = 360603


def rejection_reason(
    *, is_dead: bool, is_ghost: bool, is_dying: bool, is_death_disabled: bool, has_no_deaths_buff: bool
) -> Optional[str]:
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
    if has_no_deaths_buff:
        return "The Sim has a buff that refuses every death."
    return None


def is_dying(sim: Any) -> bool:
    """Return whether the Sim has a death interaction queued or running."""
    return get_death_interaction(sim) is not None


def has_no_deaths_buff(sim: Any) -> bool:
    """Return whether the Sim has the buff with which the game refuses every death."""
    buff = tuning_lookup.loaded_tuning(sims4.resources.Types.BUFF, NO_DEATHS_BUFF_ID)
    # A buff that is not loaded is one that no Sim can have.
    return buff is not None and bool(sim.has_buff(buff))


def game_refusal_reason(sim: Any, native_interaction_id: int, target_object: Any = None) -> Optional[str]:
    """Return why the game would refuse to push the death on the Sim, or None when it would accept it, without pushing it."""
    try:
        interaction = _loaded_interaction(native_interaction_id)
        if interaction is None:
            return "The interaction is not loaded."
        # The same test that the push runs, so it also covers what a patch or another mod adds.
        result = sim.test_super_affordance(interaction, target_object, _death_context(sim))
        if result:
            return None
        return str(result.reason)
    except Exception:
        # The death stays offered: the push still runs the game's tests.
        log.log(traceback.format_exc())
        return None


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
            has_no_deaths_buff=has_no_deaths_buff(sim),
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
    interaction = _loaded_interaction(native_interaction_id)
    if interaction is None:
        log.log("Death {} not pushed: the interaction is not loaded.".format(native_interaction_id))
        return False

    result = sim.push_super_affordance(interaction, target_object, _death_context(sim))
    if not result:
        log.log("Death {} not pushed: {}".format(native_interaction_id, result.test_result.reason))
        return False

    log.log("Death {} pushed on {!r}".format(native_interaction_id, sim.sim_info))
    return True


def _loaded_interaction(native_interaction_id: int) -> Any:
    """Return the loaded death interaction, or None when the game has not loaded it."""
    return tuning_lookup.loaded_tuning(sims4.resources.Types.INTERACTION, native_interaction_id)


def _death_context(sim: Any) -> Any:
    """Return the context a death is run with, the same for asking the game and for pushing."""
    return InteractionContext(sim, InteractionContext.SOURCE_PIE_MENU, Priority.Critical)
