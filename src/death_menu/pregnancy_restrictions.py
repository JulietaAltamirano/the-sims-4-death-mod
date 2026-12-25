"""Decide which deaths a Sim's pregnancy allows."""

import traceback
from typing import Any, Iterable, Tuple

import services
import sims4.resources
from event_testing.resolver import SingleSimResolver

from death_menu import log
from death_menu.death_catalog import DeathEntry


# testSet_PregnantDisallow, in the tuning of build 1.130.87.1020.
PREGNANCY_TEST_SET_ID = 25731


def entries_for_pregnancy(entries: Iterable[DeathEntry], pregnancy_blocks: bool) -> Tuple[DeathEntry, ...]:
    """Return, in their order, the entries left once a pregnancy that blocks deaths is taken into account."""
    return tuple(entry for entry in entries if not (pregnancy_blocks and entry.blocked_by_pregnancy))


def pregnancy_blocks_death(sim_info: Any) -> bool:
    """Run the game's own pregnancy test set on the Sim and return whether it fails."""
    # The game's rule is run instead of copied, so that a patch moving its threshold is followed. When it cannot be run the
    # deaths stay offered: the native test still refuses the push.
    try:
        manager_type = sims4.resources.Types.SNIPPET
        test_set_key = sims4.resources.get_resource_key(PREGNANCY_TEST_SET_ID, manager_type)
        test_set = services.get_instance_manager(manager_type).types.get(test_set_key)
        if test_set is None:
            log.log("Pregnancy not checked: test set {} is not loaded.".format(PREGNANCY_TEST_SET_ID))
            return False
        return not test_set(SingleSimResolver(sim_info))
    except Exception:
        log.log(traceback.format_exc())
        return False
