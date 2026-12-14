"""The interaction behind the "Death..." menu."""

import traceback
from typing import Any, Generator

from event_testing.results import TestResult
from interactions.base.immediate_interaction import ImmediateSuperInteraction

from death_menu import log
from death_menu import menu_rules


TEST_OPTION_ID = "test"


# Class responsibility: Offer the menu option to the controlled Sim and act when it is picked.
class DeathMenuInteraction(ImmediateSuperInteraction):
    @classmethod
    def _test(cls, target: Any, context: Any, **kwargs: Any) -> TestResult:
        """Hide the option unless the menu is offered, then run the game's own tests."""
        if not _is_offered(target, context):
            # A failure without a tooltip hides the option instead of showing it disabled.
            return TestResult(False, "The Death menu is not offered here.")
        return super()._test(target, context, **kwargs)

    def _run_interaction_gen(self, timeline: Any) -> Generator[Any, Any, Any]:
        """Log the picked option; for now it has no effect on the Sim."""
        try:
            log.log("Menu option {} picked by {!r}".format(TEST_OPTION_ID, self.target.sim_info))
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
        )
    except Exception:
        # The game would catch this too, but only reports it to a logger the player cannot read.
        log.log(traceback.format_exc())
        return False
