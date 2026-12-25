"""Ask the game whether a pack can be used, and keep the deaths whose packs all can."""

import traceback
from typing import List, Tuple

import sims4.common

from death_menu import log
from death_menu.death_catalog import DeathEntry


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


def entries_for_packs(entries: Tuple[DeathEntry, ...]) -> Tuple[DeathEntry, ...]:
    """Keep, in order, the entries whose required packs are all available, logging in one line those left out."""
    kept: List[DeathEntry] = []
    left_out: List[str] = []
    for entry in entries:
        # This runs before the catalog validates the entries, so a malformed one must not stop the others.
        try:
            missing = [pack_name for pack_name in entry.required_packs if not is_pack_available(pack_name)]
            if missing:
                left_out.append("{!r} (missing {})".format(entry.death_id, ", ".join(missing)))
                continue
        except Exception:
            log.log("Death {!r} dropped: {}".format(getattr(entry, "death_id", entry), traceback.format_exc()))
            continue
        kept.append(entry)
    if left_out:
        log.log("Deaths left out for their packs: {}.".format("; ".join(left_out)))
    return tuple(kept)
