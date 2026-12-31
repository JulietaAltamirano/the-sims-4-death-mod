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
# buff_FairyJourney_Mortal, the "Mundane Calling" moodlet, in the same tuning.
MUNDANE_CALLING_BUFF_ID = 441510
# trait_Cringe of EP15 and trait_Shady of EP18, which death_Laughter refuses, in the same tuning.
CRINGE_TRAIT_ID = 341153
SHADY_TRAIT_ID = 396064
# The buffs that the tests of some deaths refuse, in the same tuning: Shocked Giggles refuses laughter, the two Werebies buffs anger,
# and Adventure Awaits! overheating and freezing.
SHOCKED_GIGGLES_BUFF_ID = 372275
WEREBIES_BUFF_IDS = (288320, 288321)
ADVENTURE_AWAITS_BUFF_ID = 478659
# commodity_Fame_Quirk_EmotionBomb_Anger of EP06, which death_Anger asks to be 0, in the same tuning.
ANGER_BOMB_STATISTIC_ID = 200818
# posture_Swim and posture_WaterScooter, which some deaths require or prohibit, in the same tuning.
SWIM_POSTURE_ID = 39398
WATER_SCOOTER_POSTURE_ID = 199821


# Class responsibility: Describe one condition: how to check it on a Sim and which text tells the player that it is missing.
@dataclass(frozen=True)
class Condition:
    is_met: Callable[[Any], bool]
    tooltip_key_id: int


def _is_swimming(sim: Any) -> bool:
    """Check that the Sim is swimming, in a pool or in the ocean, and not on a water scooter, a canoe or a float."""
    return _is_in_posture(sim, SWIM_POSTURE_ID)


def _is_not_swimming(sim: Any) -> bool:
    """Check that the Sim is neither swimming nor on a water scooter, with which the game refuses some deaths."""
    return not _is_in_posture(sim, SWIM_POSTURE_ID, WATER_SCOOTER_POSTURE_ID)


def _is_in_posture(sim: Any, *posture_ids: int) -> bool:
    """Check what the game's own posture test checks: whether the Sim has any of the postures."""
    postures = [tuning_lookup.loaded_tuning(sims4.resources.Types.POSTURE, posture_id) for posture_id in posture_ids]
    return any(aspect.posture_type in postures for aspect in sim.posture_state.aspects)


def _is_out_of_water(sim: Any) -> bool:
    """Check that the Sim is not on the water: swimming, or on a water scooter, a canoe or a float."""
    # The game measures the water depth instead, which it refuses in a pool too. All of these use the pool surface.
    return sim.routing_surface.type != SurfaceType.SURFACETYPE_POOL


def _is_teen_or_prankster(sim: Any) -> bool:
    """Check what the game asks of a Sim to start the pranks that cause some deaths."""
    # Their death interactions do not test this, only what causes them does.
    if sim.sim_info.age.name == "TEEN":
        return True
    return _has_trait(sim, PRANKSTER_TRAIT_ID)


def _is_drained(sim: Any) -> bool:
    """Check that the Sim was drained by a cowplant, as death_Cowplant asks."""
    return _has_any_buff(sim, *DRAINED_BUFF_IDS)


def _has_any_buff(sim: Any, *buff_ids: int) -> bool:
    """Check that the Sim has at least one of the buffs with the ids."""
    buffs = (tuning_lookup.loaded_tuning(sims4.resources.Types.BUFF, buff_id) for buff_id in buff_ids)
    # The buffs of a pack are not loaded without it.
    return any(buff is not None and sim.has_buff(buff) for buff in buffs)


def _is_in_ocean_if_vampire(sim: Any) -> bool:
    """Check that the Sim is not a vampire, or swims in the ocean."""
    # death_Drown refuses vampires, while Death_Drowning_Ocean does not.
    return death_catalog.VAMPIRE not in occult_compatibility.occults_of(sim.sim_info) or death_variants.is_in_ocean(sim)


def _has_no_mundane_calling(sim: Any) -> bool:
    """Check that the Sim does not have the Mundane Calling moodlet, with which the game refuses emotional deaths."""
    return not _has_any_buff(sim, MUNDANE_CALLING_BUFF_ID)


def _has_no_shocked_giggles(sim: Any) -> bool:
    """Check that the Sim does not have the Shocked Giggles moodlet, with which the game refuses the death by laughter."""
    return not _has_any_buff(sim, SHOCKED_GIGGLES_BUFF_ID)


def _has_no_werebies(sim: Any) -> bool:
    """Check that the Sim does not have Werebies, with which the game refuses the death by anger."""
    return not _has_any_buff(sim, *WEREBIES_BUFF_IDS)


def _has_no_anger_bomb(sim: Any) -> bool:
    """Check what the game asks of the Anger Bomb statistic to run the death by anger: that it is 0 or missing."""
    # It outlasts the Anger Bomb moodlet, so the statistic is read instead of the buff.
    statistic = tuning_lookup.loaded_tuning(sims4.resources.Types.STATISTIC, ANGER_BOMB_STATISTIC_ID)
    if statistic is None:
        return True
    tracker = sim.sim_info.get_tracker(statistic)
    instance = None if tracker is None else tracker.get_statistic(statistic)
    return instance is None or instance.get_user_value() == 0


def _has_no_adventure_awaits(sim: Any) -> bool:
    """Check that the Sim does not have Adventure Awaits!, with which the game refuses the deaths by temperature."""
    return not _has_any_buff(sim, ADVENTURE_AWAITS_BUFF_ID)


def _has_no_cringe_trait(sim: Any) -> bool:
    """Check that the Sim does not have the Cringe trait, with which the game refuses the death by laughter."""
    return not _has_trait(sim, CRINGE_TRAIT_ID)


def _has_no_shady_trait(sim: Any) -> bool:
    """Check that the Sim does not have the Shady trait, with which the game refuses the death by laughter."""
    return not _has_trait(sim, SHADY_TRAIT_ID)


def _has_trait(sim: Any, trait_id: int) -> bool:
    """Check that the Sim has the trait with the id."""
    trait = tuning_lookup.loaded_tuning(sims4.resources.Types.TRAIT, trait_id)
    # The trait comes with a pack, so without it no Sim has it.
    return trait is not None and bool(sim.sim_info.has_trait(trait))


def _is_outdoors(sim: Any) -> bool:
    """Check what the game's own is_outside location test checks."""
    # is_outside is None when the game cannot read the location, which counts as indoors.
    return not sim.is_hidden() and bool(sim.is_outside)


CONDITIONS: Dict[str, Condition] = {
    death_catalog.SWIMMING: Condition(_is_swimming, 0xE0AE878C),  # DeathMenu_Tooltip_Swimming
    death_catalog.NOT_SWIMMING: Condition(_is_not_swimming, 0xC8C103AB),  # DeathMenu_Tooltip_OutOfWater
    death_catalog.OUTDOORS: Condition(_is_outdoors, 0x90139E20),  # DeathMenu_Tooltip_Outdoors
    death_catalog.OUT_OF_WATER: Condition(_is_out_of_water, 0xC8C103AB),  # DeathMenu_Tooltip_OutOfWater
    death_catalog.TEEN_OR_PRANKSTER: Condition(_is_teen_or_prankster, 0x7A4DFF52),  # DeathMenu_Tooltip_TeenOrPrankster
    death_catalog.DRAINED: Condition(_is_drained, 0x33CC267F),  # DeathMenu_Tooltip_CowplantNotDrained
    death_catalog.VAMPIRE_IN_OCEAN: Condition(_is_in_ocean_if_vampire, 0xC9B59F10),  # DeathMenu_Tooltip_VampireInOcean
    death_catalog.NO_MUNDANE_CALLING: Condition(_has_no_mundane_calling, 0x659201FC),  # DeathMenu_Tooltip_NoMundaneCalling
    death_catalog.NO_CRINGE: Condition(_has_no_cringe_trait, 0xD234C93C),  # DeathMenu_Tooltip_NoCringe
    death_catalog.NO_SHADY: Condition(_has_no_shady_trait, 0xA64BE7C9),  # DeathMenu_Tooltip_NoShady
    death_catalog.NO_SHOCKED_GIGGLES: Condition(_has_no_shocked_giggles, 0x3D6C656B),  # DeathMenu_Tooltip_NoShockedGiggles
    death_catalog.NO_WEREBIES: Condition(_has_no_werebies, 0x835BE5D6),  # DeathMenu_Tooltip_NoWerebies
    death_catalog.NO_ANGER_BOMB: Condition(_has_no_anger_bomb, 0x3DC44C13),  # DeathMenu_Tooltip_NoAngerBomb
    death_catalog.NO_ADVENTURE_AWAITS: Condition(_has_no_adventure_awaits, 0x0F353F67),  # DeathMenu_Tooltip_NoAdventureAwaits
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
