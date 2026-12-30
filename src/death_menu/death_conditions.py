"""The extra conditions a death may need, the only place that reads the game for them."""

import traceback
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Optional

import sims4.resources
from routing import SurfaceType

from death_menu import death_catalog
from death_menu import death_variants
from death_menu import log
from death_menu import occult_compatibility
from death_menu import tuning_lookup


# trait_TeenPranks_Prankster, which testSet_TeenPranks_AgeorTrait accepts in place of being a teen, in the tuning of build
# 1.130.87.1020.
PRANKSTER_TRAIT_ID = 292269
# Buff_Drained and the two EP17 buffs that the buff test of death_Cowplant accepts, in the same tuning.
DRAINED_BUFF_IDS = (12396, 420855, 420856)
# trait_OccultWerewolf_WereForm, which a werewolf has only while in beast form, in the same tuning.
BEAST_FORM_TRAIT_ID = 276222
# buff_FairyJourney_Mortal, the "Mundane Calling" moodlet, in the same tuning.
MUNDANE_CALLING_BUFF_ID = 441510


# Class responsibility: Describe one condition: how to check it on a Sim and which text tells the player that it is missing.
@dataclass(frozen=True)
class Condition:
    is_met: Callable[[Any], bool]
    tooltip_key_id: int


def _is_swimming(sim: Any) -> bool:
    """Check that the Sim is swimming, in a pool or in the ocean."""
    # Both use the pool surface, which is what the game's own swim_location test calls being in the water.
    return sim.routing_surface.type == SurfaceType.SURFACETYPE_POOL


def _is_out_of_water(sim: Any) -> bool:
    """Check that the Sim is not swimming, in a pool or in the ocean."""
    # The game measures the water depth instead, which it refuses in a pool too.
    return not _is_swimming(sim)


def _is_teen_or_prankster(sim: Any) -> bool:
    """Check what the game asks of a Sim to start the pranks that cause some deaths."""
    # Their death interactions do not test this, only what causes them does.
    if sim.sim_info.age.name == "TEEN":
        return True
    trait = tuning_lookup.loaded_tuning(sims4.resources.Types.TRAIT, PRANKSTER_TRAIT_ID)
    # The trait comes with a pack, so without it no Sim has it.
    return trait is not None and bool(sim.sim_info.has_trait(trait))


def _is_drained(sim: Any) -> bool:
    """Check that the Sim was drained by a cowplant, as death_Cowplant asks."""
    buffs = (tuning_lookup.loaded_tuning(sims4.resources.Types.BUFF, buff_id) for buff_id in DRAINED_BUFF_IDS)
    # The buffs of a pack are not loaded without it.
    return any(buff is not None and sim.has_buff(buff) for buff in buffs)


def _is_in_ocean_if_vampire(sim: Any) -> bool:
    """Check that the Sim is not a vampire, or swims in the ocean."""
    # death_Drown refuses vampires, while Death_Drowning_Ocean does not.
    return death_catalog.VAMPIRE not in occult_compatibility.occults_of(sim.sim_info) or death_variants.is_in_ocean(sim)


def _is_not_in_beast_form(sim: Any) -> bool:
    """Check that the Sim is not in beast form, which makes it immune to the temperature."""
    trait = tuning_lookup.loaded_tuning(sims4.resources.Types.TRAIT, BEAST_FORM_TRAIT_ID)
    # The trait comes with a pack, so without it no Sim has it.
    return trait is None or not sim.sim_info.has_trait(trait)


def _has_no_mundane_calling(sim: Any) -> bool:
    """Check that the Sim does not have the Mundane Calling moodlet, with which the game refuses emotional deaths."""
    buff = tuning_lookup.loaded_tuning(sims4.resources.Types.BUFF, MUNDANE_CALLING_BUFF_ID)
    return buff is None or not sim.has_buff(buff)


def _is_outdoors(sim: Any) -> bool:
    """Check what the game's own is_outside location test checks."""
    # is_outside is None when the game cannot read the location, which counts as indoors.
    return not sim.is_hidden() and bool(sim.is_outside)


CONDITIONS: Dict[str, Condition] = {
    death_catalog.SWIMMING: Condition(_is_swimming, 0xE0AE878C),  # DeathMenu_Tooltip_Swimming
    death_catalog.OUTDOORS: Condition(_is_outdoors, 0x90139E20),  # DeathMenu_Tooltip_Outdoors
    death_catalog.OUT_OF_WATER: Condition(_is_out_of_water, 0xC8C103AB),  # DeathMenu_Tooltip_OutOfWater
    death_catalog.TEEN_OR_PRANKSTER: Condition(_is_teen_or_prankster, 0x7A4DFF52),  # DeathMenu_Tooltip_TeenOrPrankster
    death_catalog.DRAINED: Condition(_is_drained, 0x33CC267F),  # DeathMenu_Tooltip_CowplantNotDrained
    death_catalog.VAMPIRE_IN_OCEAN: Condition(_is_in_ocean_if_vampire, 0xC9B59F10),  # DeathMenu_Tooltip_VampireInOcean
    death_catalog.NOT_IN_BEAST_FORM: Condition(_is_not_in_beast_form, 0x58E431D2),  # DeathMenu_Tooltip_NotInBeastForm
    death_catalog.NO_MUNDANE_CALLING: Condition(_has_no_mundane_calling, 0x659201FC),  # DeathMenu_Tooltip_NoMundaneCalling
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
