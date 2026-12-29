"""Start a death through the meal that causes it, the only place that reads what a Sim is eating."""

import traceback
from typing import Any

import sims4.resources

from death_menu import death_catalog
from death_menu import log
from death_menu import tuning_lookup


# generic_consume_food, the interaction a Sim runs while it eats a dish, in the tuning of build 1.130.87.1020.
CONSUME_FOOD_ID = 13433
# The value that the game's own loot sets to make a meal deadly.
DEADLY_VALUE = -1


def is_eating(sim: Any, meal: death_catalog.DeathMeal) -> bool:
    """Return whether the Sim is eating one of the meal's dishes, not counting a meal that is only queued."""
    try:
        # si_state holds the interactions that are running; the queued ones are not in it yet.
        for interaction in sim.si_state:
            if interaction.affordance.guid64 != CONSUME_FOOD_ID:
                continue
            if getattr(interaction.target, "guid64", None) in meal.dish_ids:
                return True
    except Exception:
        # A meal that cannot be read counts as not eaten, so the death still runs, without its animation.
        log.log(traceback.format_exc())
    return False


def make_deadly(sim: Any, meal: death_catalog.DeathMeal) -> bool:
    """Make the meal the Sim is eating end in death, and return whether it was done."""
    try:
        commodity = tuning_lookup.loaded_tuning(sims4.resources.Types.STATISTIC, meal.commodity_id)
        if commodity is None:
            log.log("Meal not made deadly: the commodity {} is not loaded.".format(meal.commodity_id))
            return False
        # The game only adds this commodity to a Sim whose dish turns out to be deadly.
        sim.commodity_tracker.set_value(commodity, DEADLY_VALUE, add=True)
        log.log("Meal made deadly on {!r}".format(sim.sim_info))
        return True
    except Exception:
        log.log(traceback.format_exc())
        return False
