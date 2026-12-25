"""Add the "Death..." menu to Sims once the game has loaded its tuning."""

import traceback
from typing import Any, List, Set, Tuple

import services
import sims4.resources

from death_menu import death_catalog
from death_menu import log
from death_menu import menu_categories
from death_menu import pack_detection
from death_menu import pack_modules
from death_menu.death_catalog import DeathEntry


# `object_sim`, the human Sims: pets and horses have their own tuning.
SIM_TUNING_ID = 14965
# FNV-1 64 of the tuning name with the high bit set, as Sims 4 Studio generates ids, to stay clear of EA's.
INTERACTION_ID = 0xDC5CFE205ADC7B48  # ts4m_DeathMenu_Interaction

_REQUIRED_MANAGER_COUNT = 2
_loaded_manager_types: Set[Any] = set()


def register_load_callbacks() -> None:
    """Ask the game to report when the Sim tuning and the interactions have loaded."""
    for manager_type in (sims4.resources.Types.OBJECT, sims4.resources.Types.INTERACTION):
        services.get_instance_manager(manager_type).add_on_load_complete(_on_manager_loaded)


def _on_manager_loaded(manager: Any) -> None:
    """Load the catalog and add the menu once both managers have reported."""
    # The game does not catch errors here, so one would stop the callbacks of other mods.
    try:
        _loaded_manager_types.add(manager.TYPE)
        if len(_loaded_manager_types) == _REQUIRED_MANAGER_COUNT:
            # Here and not at import, because the entries are checked against the packs and the tuning the game has loaded.
            entries = pack_detection.entries_for_packs(pack_modules.load_entries())
            death_catalog.load(_entries_with_loaded_interaction(entries))
            _add_menu_to_sims()
    except Exception:
        log.log(traceback.format_exc())


def _entries_with_loaded_interaction(entries: Tuple[DeathEntry, ...]) -> Tuple[DeathEntry, ...]:
    """Keep the entries whose native interaction is loaded, logging each one that is dropped."""
    manager_type = sims4.resources.Types.INTERACTION
    loaded = services.get_instance_manager(manager_type).types
    kept: List[DeathEntry] = []
    for entry in entries:
        # This runs before the catalog validates the entries, so a malformed one must not stop the others here either.
        try:
            key = sims4.resources.get_resource_key(entry.native_interaction_id, manager_type)
            # A wrong id, or a death that a patch removed, would be offered in the menu and then do nothing.
            if loaded.get(key) is None:
                message = "Death {!r} dropped: its interaction ({}) is not loaded."
                log.log(message.format(entry.death_id, entry.native_interaction_id))
                continue
        except Exception:
            log.log("Death {!r} dropped: {}".format(getattr(entry, "death_id", entry), traceback.format_exc()))
            continue
        kept.append(entry)
    return tuple(kept)


def _add_menu_to_sims() -> None:
    """Add the interaction to the Sim tuning, unless something it needs is missing."""
    types = sims4.resources.Types
    sim_tuning = _find_tuning(types.OBJECT, SIM_TUNING_ID, "the Sim tuning")
    interaction = _find_tuning(types.INTERACTION, INTERACTION_ID, "the interaction of DeathMenu.package")
    # Every category is looked up, so that the log names all the missing ones and not only the first.
    categories = [
        _find_tuning(types.PIE_MENU_CATEGORY, category_id, "the {} menu category of DeathMenu.package".format(name))
        for name, category_id in menu_categories.CATEGORY_IDS.items()
    ]
    if sim_tuning is None or interaction is None or None in categories:
        return

    # The game runs the load callbacks again when a pack is hot-loaded.
    if interaction not in sim_tuning._super_affordances:
        sim_tuning._super_affordances = tuple(sim_tuning._super_affordances) + (interaction,)
        log.log("Death menu added to Sims.")


def _find_tuning(manager_type: Any, instance_id: int, description: str) -> Any:
    """Return the loaded tuning, or log what is missing and return None."""
    loaded = services.get_instance_manager(manager_type).types
    # Read from `types` because the object manager's `get` looks up catalog objects, not tuning.
    tuning = loaded.get(sims4.resources.get_resource_key(instance_id, manager_type))
    if tuning is None:
        log.log("Death menu not added: {} ({}) is not loaded.".format(description, instance_id))
    return tuning
