"""Decide whether a Sim can be given a death."""

from typing import Any, Optional

from interactions.utils.death import get_death_interaction


def rejection_reason(*, is_dead: bool, is_ghost: bool, is_dying: bool) -> Optional[str]:
    """Return None when the Sim can die, otherwise a short reason for the log."""
    if is_dead:
        return "The Sim is already dead."
    # Ghost status comes from traits, which is_dead does not read, so both are checked.
    if is_ghost:
        return "The Sim is a ghost."
    # Checked so that a second request cannot start while the first death is still running.
    if is_dying:
        return "The Sim is already dying."
    return None


def is_dying(sim: Any) -> bool:
    """Return whether the Sim has a death interaction queued or running."""
    return get_death_interaction(sim) is not None
