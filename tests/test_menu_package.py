import ast
import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import Dict

import pytest

from death_menu import interaction_registry
from package_builder import category_simdata
from package_builder import menu_package


REPOSITORY = Path(__file__).resolve().parents[1]
SOURCES = REPOSITORY / "package"


def read_tuning(file_name: str) -> ElementTree.Element:
    """Parse one of the mod's tuning files."""
    return ElementTree.fromstring((SOURCES / "tuning" / file_name).read_bytes())


def read_values(root: ElementTree.Element) -> Dict[str, str]:
    """Return the value of each tunable of a tuning file."""
    return {element.get("n"): element.text for element in root}


def write_sources(source_dir: Path, category_tunables: str) -> None:
    """Write a package source folder holding one category with the given tunables."""
    (source_dir / "tuning").mkdir(parents=True)
    (source_dir / "strings").mkdir()
    (source_dir / "tuning" / "category.xml").write_text(
        '<I c="PieMenuCategory" i="pie_menu_category" n="Test" s="7">{}</I>'.format(category_tunables), encoding="utf-8"
    )
    (source_dir / "strings" / "en-us.json").write_text('{"0x00000001": "Test"}', encoding="utf-8")


def test_sources_give_every_resource_the_game_needs() -> None:
    """When the mod's sources are built, they give the interaction, the category, its SimData and the English table."""
    resources = menu_package.build_menu_resources(SOURCES)

    keys = {(resource.type_id, resource.instance_id) for resource in resources if resource.type_id != 0x220557DA}
    assert keys == {
        (0xE882D22F, interaction_registry.INTERACTION_ID),
        (0x03E9D964, interaction_registry.ROOT_CATEGORY_ID),
        (0x545AC67A, interaction_registry.ROOT_CATEGORY_ID),
    }
    assert [resource.instance_id >> 56 for resource in resources if resource.type_id == 0x220557DA] == [0]


def test_interaction_tuning_uses_the_script_class_as_a_cheat() -> None:
    """When the interaction tuning is read, it names an existing script class, as a cheat of the root category."""
    root = read_tuning("death-menu-interaction.xml")
    module_path = REPOSITORY / "src" / "{}.py".format(root.get("m").replace(".", "/"))
    module = ast.parse(module_path.read_text(encoding="utf-8"))

    assert root.get("c") in [node.name for node in module.body if isinstance(node, ast.ClassDef)]
    assert int(root.get("s")) == interaction_registry.INTERACTION_ID
    assert read_values(root)["cheat"] == "True"
    assert int(read_values(root)["category"]) == interaction_registry.ROOT_CATEGORY_ID


def test_root_category_is_not_collapsible_and_has_no_parent() -> None:
    """When the root category tuning is read, it has the id the script looks up, no parent and is not collapsible."""
    root = read_tuning("death-menu-category.xml")

    assert int(root.get("s")) == interaction_registry.ROOT_CATEGORY_ID
    assert read_values(root)["_collapsible"] == "False"
    assert "_parent" not in read_values(root)


def test_every_name_used_by_the_tuning_has_an_english_text() -> None:
    """When the English strings are read, no text is empty and every key the tuning uses is there."""
    texts = json.loads((SOURCES / "strings" / "en-us.json").read_text(encoding="utf-8"))
    used_keys = set()
    for tuning_path in (SOURCES / "tuning").glob("*.xml"):
        values = read_values(read_tuning(tuning_path.name))
        used_keys.update(int(value, 0) for name, value in values.items() if name in ("display_name", "_display_name"))

    assert used_keys and used_keys <= {int(key, 0) for key in texts}
    assert all(text.strip() for text in texts.values())


def test_category_names_leave_the_ellipsis_to_the_game() -> None:
    """When the category's English name is read, it has no ellipsis, because the game's menu already adds one."""
    texts = json.loads((SOURCES / "strings" / "en-us.json").read_text(encoding="utf-8"))
    name_key = int(read_values(read_tuning("death-menu-category.xml"))["_display_name"], 0)

    assert {int(key, 0): text for key, text in texts.items()}[name_key] == "Death"


def test_omitted_category_tunables_take_the_game_defaults(tmp_path: Path) -> None:
    """When a category only has a name, its SimData is collapsible, with priority 1 and no parent."""
    write_sources(tmp_path, '<T n="_display_name">0x00000001<!--Test--></T>')

    resources = menu_package.build_menu_resources(tmp_path)

    expected = category_simdata.build_category_simdata(category_simdata.Category("Test", 7, 1, True, 1, 0))
    assert expected in resources


def test_category_tunable_missing_from_the_simdata_stops_the_build(tmp_path: Path) -> None:
    """When a category sets a tunable the SimData does not carry, the build fails and names it."""
    write_sources(tmp_path, '<T n="_display_name">0x00000001</T><T n="_icon">icon</T>')

    with pytest.raises(RuntimeError, match="_icon"):
        menu_package.build_menu_resources(tmp_path)


def test_folder_without_tuning_stops_the_build(tmp_path: Path) -> None:
    """When there is no tuning file, the build fails instead of writing an empty package."""
    with pytest.raises(RuntimeError, match="No tuning files"):
        menu_package.build_menu_resources(tmp_path)
