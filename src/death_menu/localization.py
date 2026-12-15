"""Create the localized texts that the game shows, from the keys of the mod's string table."""

from typing import Any

import sims4.localization


def localized_string(string_key: int) -> Any:
    """Return the game's localized string for a key of the string table."""
    # The game's own tunables call this function to turn a tuned key into a string.
    return sims4.localization._create_localized_string(string_key)
