"""Turn the tuning and string files under package/ into the resources of DeathMenu.package."""

import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import List

from package_builder import category_simdata
from package_builder import string_table
from package_builder.package_writer import Resource


_TUNING_TYPES = {"interaction": 0xE882D22F, "pie_menu_category": 0x03E9D964}
_TUNING_GROUP = 0
_CATEGORY_TUNABLES = {"_display_name", "_collapsible", "_display_priority", "_parent"}
# FNV-1 64 of "ts4m_DeathMenu_Strings", without the top byte that holds the language.
_STRING_TABLE_ID = 0xCBD7EBB197E06A


def build_menu_resources(source_dir: Path) -> List[Resource]:
    """Build every resource of the package from the sources in source_dir."""
    tuning_paths = sorted((source_dir / "tuning").glob("*.xml"))
    if not tuning_paths:
        raise RuntimeError("No tuning files found under {}.".format(source_dir))

    resources = []
    for tuning_path in tuning_paths:
        resources.extend(_tuning_resources(tuning_path))
    resources.append(_english_strings(source_dir / "strings" / "en-us.json"))
    return resources


def _tuning_resources(tuning_path: Path) -> List[Resource]:
    """Build the resource of one tuning file, plus its SimData if the game's client needs it."""
    data = tuning_path.read_bytes()
    root = ElementTree.fromstring(data)
    instance_type = root.get("i")
    resources = [Resource(_TUNING_TYPES[instance_type], _TUNING_GROUP, int(root.get("s")), data)]
    if instance_type == "pie_menu_category":
        resources.append(category_simdata.build_category_simdata(_read_category(root)))
    return resources


def _read_category(root: ElementTree.Element) -> category_simdata.Category:
    """Read the values the SimData repeats from a category tuning, using the game's defaults."""
    values = {element.get("n"): element.text for element in root}
    # A tunable left out of the SimData would reach the server but not the menu the player sees.
    unsupported = sorted(set(values) - _CATEGORY_TUNABLES)
    if unsupported:
        raise RuntimeError("The category SimData does not support: {}.".format(", ".join(unsupported)))

    return category_simdata.Category(
        name=root.get("n"),
        instance_id=int(root.get("s")),
        display_name_key=int(values["_display_name"], 0),
        collapsible=values.get("_collapsible", "True") == "True",
        display_priority=int(values.get("_display_priority", "1")),
        parent_id=int(values.get("_parent", "0")),
    )


def _english_strings(strings_path: Path) -> Resource:
    """Build the English string table from a JSON file of string keys and texts."""
    texts = json.loads(strings_path.read_text(encoding="utf-8"))
    strings = {int(key, 0): text for key, text in texts.items()}
    return string_table.build_string_table(string_table.ENGLISH_LOCALE, _STRING_TABLE_ID, strings)
