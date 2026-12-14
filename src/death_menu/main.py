"""Initialize the mod when the game imports this module."""

import traceback

from death_menu import MOD_VERSION
from death_menu import commands
from death_menu import interaction_registry
from death_menu import log


try:
    log.log("DeathMenu {}".format(MOD_VERSION))
    commands.register_commands()
except Exception:
    log.log(traceback.format_exc())

# Registered apart, so that a failure in the commands or in the menu leaves the other one working.
try:
    interaction_registry.register_load_callbacks()
except Exception:
    log.log(traceback.format_exc())
