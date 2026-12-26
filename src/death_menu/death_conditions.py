"""The extra conditions a death may need, the only place that reads the game for them."""

import traceback
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Optional

import services
import sims4.resources
from routing import SurfaceType

from death_menu import death_catalog
from death_menu import log


# MoodBuff_Hidden_Asleep, the buff the game's own "awake" tests of deaths exclude, in the tuning of build 1.130.87.1020.
ASLEEP_BUFF_ID = 27147
# trait_TeenPranks_Prankster, which testSet_TeenPranks_AgeorTrait accepts in place of being a teen, in the same build.
PRANKSTER_TRAIT_ID = 292269


# Class responsibility: Describe one condition: how to check it on a Sim and which text tells the player that it is missing.
@dataclass(frozen=True)
class Condition:
    is_met: Callable[[Any], bool]
    tooltip_key_id: int


def _is_swimming_in_pool(sim: Any) -> bool:
    """Check what the game's own swim_in_pool test checks."""
    # The surface alone is not enough: the ocean uses the same surface type.
    return sim.routing_surface.type == SurfaceType.SURFACETYPE_POOL and bool(sim.in_pool)


def _is_out_of_water(sim: Any) -> bool:
    """Check that the Sim is not swimming, in a pool or in the ocean."""
    # Both use the pool surface. The game measures the water depth instead, which it refuses in a pool too.
    return sim.routing_surface.type != SurfaceType.SURFACETYPE_POOL


def _is_awake(sim: Any) -> bool:
    """Check that the Sim does not have the game's hidden asleep buff."""
    return not sim.has_buff(_loaded_tuning(sims4.resources.Types.BUFF, ASLEEP_BUFF_ID))


def _is_teen_or_prankster(sim: Any) -> bool:
    """Check what the game asks of a Sim to start the pranks that cause some deaths."""
    # Their death interactions do not test this, only what causes them does.
    if sim.sim_info.age.name == "TEEN":
        return True
    trait = _loaded_tuning(sims4.resources.Types.TRAIT, PRANKSTER_TRAIT_ID)
    # The trait comes with a pack, so without it no Sim has it.
    return trait is not None and bool(sim.sim_info.has_trait(trait))


def _loaded_tuning(manager_type: Any, tuning_id: int) -> Any:
    """Return the loaded tuning with the id, or None when the game has not loaded it."""
    tuning_key = sims4.resources.get_resource_key(tuning_id, manager_type)
    return services.get_instance_manager(manager_type).types.get(tuning_key)


def _is_outdoors(sim: Any) -> bool:
    """Check what the game's own is_outside location test checks."""
    # is_outside is None when the game cannot read the location, which counts as indoors.
    return not sim.is_hidden() and bool(sim.is_outside)


CONDITIONS: Dict[str, Condition] = {
    death_catalog.SWIMMING_IN_POOL: Condition(_is_swimming_in_pool, 0xCB1AA763),  # DeathMenu_Tooltip_SwimmingInPool
    death_catalog.OUTDOORS: Condition(_is_outdoors, 0x90139E20),  # DeathMenu_Tooltip_Outdoors
    death_catalog.OUT_OF_WATER: Condition(_is_out_of_water, 0xC8C103AB),  # DeathMenu_Tooltip_OutOfWater
    death_catalog.AWAKE: Condition(_is_awake, 0x87548878),  # DeathMenu_Tooltip_Awake
    death_catalog.TEEN_OR_PRANKSTER: Condition(_is_teen_or_prankster, 0x7A4DFF52),  # DeathMenu_Tooltip_TeenOrPrankster
}


def unmet_tooltip_key(sim: Any, condition_ids: Iterable[str]) -> Optional[int]:
    """Return the tooltip key of the first condition that does not hold for the Sim, or None when all of them hold."""
    for condition_id in condition_ids:
        condition = CONDITIONS[condition_id]
        try:
            is_met = condition.is_met(sim)
        except Exception:
            # The option shows disabled, which is safer than offering a death the game may not be able to run.
            log.log(traceback.format_exc())
            is_met = False
        if not is_met:
            return condition.tooltip_key_id
    return None
