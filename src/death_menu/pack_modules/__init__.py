"""The death entries of the base game and of each pack, listed explicitly so that the load order is visible."""

from typing import Tuple

from death_menu.death_catalog import DeathEntry
from death_menu.pack_modules import base_game

ENTRIES: Tuple[DeathEntry, ...] = base_game.ENTRIES
