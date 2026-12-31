import importlib
import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from types import ModuleType
from typing import Dict, Set

from death_menu import death_conditions
from death_menu import pack_modules


SOURCES = Path(__file__).resolve().parents[1] / "package"
TUNING_NAME_TUNABLES = ("display_name", "_display_name")


def english_texts() -> Dict[int, str]:
    """Read the English string table by string key."""
    texts = json.loads((SOURCES / "strings" / "en-us.json").read_text(encoding="utf-8"))
    return {int(key, 0): text for key, text in texts.items()}


def tuning_keys() -> Set[int]:
    """Return the string keys that the tuning files name."""
    keys = set()
    for tuning_path in (SOURCES / "tuning").glob("*.xml"):
        for element in ElementTree.fromstring(tuning_path.read_bytes()):
            if element.get("n") in TUNING_NAME_TUNABLES:
                keys.add(int(element.text, 0))
    return keys


def catalog_keys() -> Set[int]:
    """Return the string keys of the names and tooltips of every listed death."""
    keys = set()
    for module_name in pack_modules.MODULE_NAMES:
        for entry in importlib.import_module("death_menu.pack_modules." + module_name).ENTRIES:
            keys.add(entry.name_key_id)
            if entry.target is not None:
                keys.add(entry.target.missing_tooltip_key_id)
                if entry.target.required_state_id is not None:
                    keys.add(entry.target.wrong_state_tooltip_key_id)
            if entry.meal is not None:
                keys.add(entry.meal.missing_tooltip_key_id)
    return keys


def test_english_table_has_exactly_the_keys_the_mod_uses(death_interaction: ModuleType) -> None:
    """When the keys of the deaths, conditions, refusal tooltip and tuning are collected, they are the English table's keys."""
    used = tuning_keys() | catalog_keys() | {death_interaction.GAME_REFUSES_TOOLTIP_KEY}
    used.update(condition.tooltip_key_id for condition in death_conditions.CONDITIONS.values())
    translated = set(english_texts())

    missing = sorted(hex(key) for key in used - translated)
    unused = sorted(hex(key) for key in translated - used)
    assert (missing, unused) == ([], [])


def test_english_table_has_no_blank_text() -> None:
    """When the English texts are read, none is blank."""
    assert [hex(key) for key, text in english_texts().items() if not text.strip()] == []
