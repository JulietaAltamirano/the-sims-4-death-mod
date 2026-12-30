"""The interaction behind the "Death..." menu."""

import traceback
from typing import Any, Generator, Optional

import services
import sims4.resources
from event_testing.results import TestResult
from interactions.aop import AffordanceObjectPair
from interactions.base.immediate_interaction import ImmediateSuperInteraction
from sims4.utils import flexmethod
from singletons import DEFAULT

from death_menu import age_restrictions
from death_menu import death_catalog
from death_menu import death_conditions
from death_menu import death_manager
from death_menu import death_meal
from death_menu import death_targets
from death_menu import death_variants
from death_menu import localization
from death_menu import log
from death_menu import menu_categories
from death_menu import menu_rules
from death_menu import occult_compatibility
from death_menu import pregnancy_restrictions


# DeathMenu_Tooltip_GameRefuses, for a refusal that no condition of the mod explains.
GAME_REFUSES_TOOLTIP_KEY = 0x25E27FD4


# Class responsibility: Offer the catalog deaths to the controlled Sim and run the one that is picked.
class DeathMenuInteraction(ImmediateSuperInteraction):
    def __init__(self, aop: Any, context: Any, entry: Optional[death_catalog.DeathEntry] = None, **kwargs: Any) -> None:
        """Keep the catalog entry that this item stands for."""
        super().__init__(aop, context, **kwargs)
        self.entry = entry

    @classmethod
    def potential_interactions(cls, target: Any, context: Any, **kwargs: Any) -> Generator[Any, None, None]:
        """Offer one menu item per catalog entry the target's age, pregnancy and occult allow; the visibility test runs on each."""
        age_name = _age_name(target)
        if age_name is None:
            return
        # An entry that age, pregnancy or occult rule out is left out, not failed in _test, so "Death..." disappears when none is left.
        entries = age_restrictions.entries_for_age(death_catalog.active_entries(), age_name)
        pregnancy_blocks = pregnancy_restrictions.pregnancy_blocks_death(target.sim_info)
        entries = pregnancy_restrictions.entries_for_pregnancy(entries, pregnancy_blocks)
        for entry in occult_compatibility.entries_for_occults(entries, occult_compatibility.occults_of(target.sim_info)):
            yield AffordanceObjectPair(cls, target, cls, None, entry=entry, **kwargs)

    @flexmethod
    def _get_name(cls, inst: Any, target: Any = DEFAULT, context: Any = DEFAULT, entry: Any = None, **interaction_parameters: Any) -> Any:
        """Return the localized name of the death, read from the item or from its parameters."""
        entry = inst.entry if inst is not None else entry
        return localization.localized_string(entry.name_key_id)

    @flexmethod
    def get_pie_menu_category(cls, inst: Any, entry: Any = None, **interaction_parameters: Any) -> Any:
        """Return the loaded tuning of the category that shows the death."""
        entry = inst.entry if inst is not None else entry
        manager_type = sims4.resources.Types.PIE_MENU_CATEGORY
        category_key = sims4.resources.get_resource_key(menu_categories.CATEGORY_IDS[entry.category], manager_type)
        # The registry only adds the menu when every category is loaded, so a missing one is a bug worth an error.
        return services.get_instance_manager(manager_type).types[category_key]

    @flexmethod
    def get_display_tooltip(
        cls, inst: Any, override: Any = None, context: Any = DEFAULT, entry: Any = None, **interaction_parameters: Any
    ) -> Any:
        """Return the tooltip of an enabled option: what its death lacks to run with its animation, or else None."""
        # The game builds the whole pie menu around this call, so an error here must not reach it.
        try:
            entry = inst.entry if inst is not None else entry
            context = inst.context if context is DEFAULT else context
            tooltip_key = _missing_tooltip_key(context.sim, entry)
            if tooltip_key is not None:
                return localization.localized_string(tooltip_key)
        except Exception:
            log.log(traceback.format_exc())
        return None

    @classmethod
    def _test(cls, target: Any, context: Any, **kwargs: Any) -> TestResult:
        """Hide the death unless the menu is offered, and disable it if a condition is unmet or the game refuses it."""
        if not _is_offered(target, context):
            # A failure without a tooltip hides the option instead of showing it disabled.
            return TestResult(False, "The Death menu is not offered here.")
        # The game passes the parameters of the item, so only the death that needs the condition is disabled.
        entry = kwargs.get("entry")
        if entry is not None:
            tooltip_key = _unmet_tooltip_key(target, entry)
            if tooltip_key is not None:
                return _disabled_result(tooltip_key)
        result = super()._test(target, context, **kwargs)
        # Asked last, so that the player reads the mod's own tooltip whenever there is one.
        if entry is not None and result and _is_refused_by_game(target, entry):
            return _disabled_result(GAME_REFUSES_TOOLTIP_KEY)
        return result

    def _run_interaction_gen(self, timeline: Any) -> Generator[Any, Any, Any]:
        """Run the native death of the picked entry."""
        try:
            _run_death(self.target, self.entry)
        except Exception:
            log.log(traceback.format_exc())
        result = yield from super()._run_interaction_gen(timeline)
        return result


def _run_death(sim: Any, entry: death_catalog.DeathEntry) -> None:
    """Start the death through the meal the Sim is eating, or else push it on its object, if any."""
    # Everything is read when the option is picked, because the Sim and the lot may have changed since the menu opened.
    if entry.meal is not None and death_meal.is_eating(sim, entry.meal):
        death_meal.make_deadly(sim, entry.meal)
        return
    target_object = _usable_object(sim, entry)
    if target_object is None and entry.target is not None and entry.target.is_required:
        log.log("Death {!r} not pushed: there is no usable object.".format(entry.death_id))
        return
    interaction_id = death_variants.interaction_id_for(sim, entry, target_object)
    death_manager.request_death(sim, interaction_id, target_object)


def _missing_tooltip_key(sim: Any, entry: death_catalog.DeathEntry) -> Optional[int]:
    """Return the key of the text that says what the death lacks to run with its animation, or None when it lacks nothing."""
    if entry.meal is not None and not death_meal.is_eating(sim, entry.meal):
        return entry.meal.missing_tooltip_key_id
    # A required target disables the option instead, and this text would replace the one that says why.
    if entry.target is not None and not entry.target.is_required and death_targets.find_target(sim, entry.target) is None:
        return entry.target.missing_tooltip_key_id
    return None


def _unmet_tooltip_key(sim: Any, entry: death_catalog.DeathEntry) -> Optional[int]:
    """Return the tooltip key of the first thing the death lacks, its required object before its conditions, or None."""
    if entry.target is not None and entry.target.is_required:
        tooltip_key = death_targets.unmet_requirement_key(sim, entry.target)
        if tooltip_key is not None:
            return tooltip_key
    return death_conditions.unmet_tooltip_key(sim, entry.conditions)


def _is_refused_by_game(sim: Any, entry: death_catalog.DeathEntry) -> bool:
    """Check whether the game would refuse the death that picking the option would push now, logging why."""
    try:
        target_object = _usable_object(sim, entry)
        interaction_id = death_variants.interaction_id_for(sim, entry, target_object)
        reason = death_manager.game_refusal_reason(sim, interaction_id, target_object)
    except Exception:
        # The option stays enabled: the push still runs the game's tests.
        log.log(traceback.format_exc())
        return False
    if reason is None:
        return False
    log.log("Death {!r} disabled, the game refuses it: {}".format(entry.death_id, reason))
    return True


def _disabled_result(tooltip_key: int) -> TestResult:
    """Build a failure that shows the option disabled, with the text of the key as its tooltip."""
    # The game calls the tooltip with the tokens of the interaction, which these texts do not use.
    return TestResult(False, "A condition of this death is not met.", tooltip=lambda *_, **__: localization.localized_string(tooltip_key))


def _usable_object(sim: Any, entry: death_catalog.DeathEntry) -> Any:
    """Return the object the death can run on now, or None when it needs none or there is none."""
    if entry.target is None:
        return None
    return death_targets.find_target(sim, entry.target)


def _age_name(target: Any) -> Optional[str]:
    """Return the name of the target's age, or None when it cannot be read."""
    try:
        return target.sim_info.age.name
    except Exception:
        # Without the age no death can be checked against it, so the menu offers none.
        log.log(traceback.format_exc())
        return None


def _is_offered(target: Any, context: Any) -> bool:
    """Read the game state the visibility rule needs, hiding the menu if that fails."""
    try:
        sim_info = context.sim.sim_info
        return menu_rules.is_menu_visible(
            is_own_sim=target is context.sim,
            is_from_pie_menu=context.source == context.SOURCE_PIE_MENU,
            is_dead=sim_info.is_dead,
            is_ghost=sim_info.is_ghost,
            is_dying=death_manager.is_dying(context.sim),
            is_death_disabled=sim_info.is_death_disabled(),
            has_no_deaths_buff=death_manager.has_no_deaths_buff(context.sim),
        )
    except Exception:
        # The game would catch this too, but only reports it to a logger the player cannot read.
        log.log(traceback.format_exc())
        return False
