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

from death_menu import death_manager
from death_menu import localization
from death_menu import log
from death_menu import menu_categories
from death_menu import menu_options
from death_menu import menu_rules


# Class responsibility: Offer the menu option to the controlled Sim and act when it is picked.
class DeathMenuInteraction(ImmediateSuperInteraction):
    def __init__(self, aop: Any, context: Any, option: Optional[menu_options.MenuOption] = None, **kwargs: Any) -> None:
        """Keep the menu option that this item stands for."""
        super().__init__(aop, context, **kwargs)
        self.option = option

    @classmethod
    def potential_interactions(cls, target: Any, context: Any, **kwargs: Any) -> Generator[Any, None, None]:
        """Offer one menu item per option; the visibility test then runs on each of them."""
        for option in menu_options.MENU_OPTIONS:
            yield AffordanceObjectPair(cls, target, cls, None, option=option, **kwargs)

    @flexmethod
    def _get_name(cls, inst: Any, target: Any = DEFAULT, context: Any = DEFAULT, option: Any = None, **interaction_parameters: Any) -> Any:
        """Return the localized name of the option, read from the item or from its parameters."""
        option = inst.option if inst is not None else option
        return localization.localized_string(option.name_key_id)

    @flexmethod
    def get_pie_menu_category(cls, inst: Any, option: Any = None, **interaction_parameters: Any) -> Any:
        """Return the loaded tuning of the category that shows the option."""
        option = inst.option if inst is not None else option
        manager_type = sims4.resources.Types.PIE_MENU_CATEGORY
        category_key = sims4.resources.get_resource_key(menu_categories.CATEGORY_IDS[option.category], manager_type)
        # The registry only adds the menu when every category is loaded, so a missing one is a bug worth an error.
        return services.get_instance_manager(manager_type).types[category_key]

    @classmethod
    def _test(cls, target: Any, context: Any, **kwargs: Any) -> TestResult:
        """Hide the option unless the menu is offered, then run the game's own tests."""
        if not _is_offered(target, context):
            # A failure without a tooltip hides the option instead of showing it disabled.
            return TestResult(False, "The Death menu is not offered here.")
        return super()._test(target, context, **kwargs)

    def _run_interaction_gen(self, timeline: Any) -> Generator[Any, Any, Any]:
        """Run the native death of the picked option; an option without one is only logged."""
        try:
            native_interaction_id = self.option.native_interaction_id
            if native_interaction_id is None:
                log.log("Menu option {} picked by {!r}".format(self.option.option_id, self.target.sim_info))
            else:
                death_manager.request_death(self.target, native_interaction_id)
        except Exception:
            log.log(traceback.format_exc())
        result = yield from super()._run_interaction_gen(timeline)
        return result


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
        )
    except Exception:
        # The game would catch this too, but only reports it to a logger the player cannot read.
        log.log(traceback.format_exc())
        return False
