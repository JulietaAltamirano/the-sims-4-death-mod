"""The death entries of the base game and of each pack, listed explicitly so that the load order is visible."""

import importlib
import traceback
from typing import List, Tuple

from death_menu import log
from death_menu.death_catalog import DeathEntry


# The modules of this folder, in the order their deaths are loaded. Each one defines an ENTRIES tuple.
MODULE_NAMES: Tuple[str, ...] = (
    "base_game",
    "ep03",
    "ep05",
    "ep06",
    "ep09",
    "ep10",
    "ep11",
    "ep12",
    "ep15",
    "ep16",
    "ep17",
    "ep19",
    "ep21",
    "gp02",
    "gp04",
    "gp06",
    "gp07",
    "gp08",
    "sp14",
    "sp16",
)


def load_entries() -> Tuple[DeathEntry, ...]:
    """Return the entries of the listed modules in their order, logging each module that cannot be loaded."""
    entries: List[DeathEntry] = []
    for module_name in MODULE_NAMES:
        # One module at a time, so that an error in one of them does not take the others' deaths out of the menu.
        try:
            module_entries = importlib.import_module("{}.{}".format(__name__, module_name)).ENTRIES
            if not isinstance(module_entries, tuple):
                raise TypeError("ENTRIES is not a tuple")
            entries.extend(module_entries)
        except Exception:
            log.log("Death module {!r} not loaded:\n{}".format(module_name, traceback.format_exc()))
    return tuple(entries)
