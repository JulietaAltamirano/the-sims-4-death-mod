"""Ask the game whether a pack can be used."""

import traceback

import sims4.common

from death_menu import log


def is_pack_available(pack_name: str) -> bool:
    """Return whether the pack named like `EP05` is available, taking an unknown name or a failed check as not available."""
    # The game's names are read here, not imported, so that a patch that renames one is logged instead of breaking the mod's import.
    try:
        pack = sims4.common.Pack.name_to_value.get(pack_name)
        # Compared with None because the base game is a member with value 0.
        if pack is None:
            log.log("Pack {!r} is unknown: taken as not available.".format(pack_name))
            return False
        # An installed pack can be turned off and an owned one can be missing, so only availability tells it can be used.
        return bool(sims4.common.is_available_pack(pack))
    except Exception:
        log.log(traceback.format_exc())
        return False
