import ast
import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from typing import Dict, List

import pytest

from death_menu import interaction_registry
from death_menu import menu_categories
from package_builder import category_simdata
from package_builder import menu_package
from package_builder import string_table


REPOSITORY = Path(__file__).resolve().parents[1]
SOURCES = REPOSITORY / "package"
CATEGORY_TYPE = 0x03E9D964
SIMDATA_TYPE = 0x545AC67A
STRING_TABLE_TYPE = 0x220557DA

# The tuning file, parent and menu position of each submenu category, which TS4M-7 defines.
ROOT_CATEGORY_ID = menu_categories.CATEGORY_IDS[menu_categories.ROOT]

SUBMENU_CATEGORIES = {
    menu_categories.ACCIDENTS: ("death-menu-category-accidents.xml", ROOT_CATEGORY_ID),
    menu_categories.EMOTIONAL: ("death-menu-category-emotional.xml", ROOT_CATEGORY_ID),
    menu_categories.NATURAL: ("death-menu-category-natural.xml", ROOT_CATEGORY_ID),
    menu_categories.PACK_SPECIFIC: ("death-menu-category-pack-specific.xml", ROOT_CATEGORY_ID),
}

PACK_SPECIFIC_ID = menu_categories.CATEGORY_IDS[menu_categories.PACK_SPECIFIC]
SUBMENU_CATEGORIES[menu_categories.CITY_LIVING] = ("death-menu-category-city-living.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.SEASONS] = ("death-menu-category-seasons.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.ECO_LIFESTYLE] = ("death-menu-category-eco-lifestyle.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.SNOWY_ESCAPE] = ("death-menu-category-snowy-escape.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.COTTAGE_LIVING] = ("death-menu-category-cottage-living.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.FOR_RENT] = ("death-menu-category-for-rent.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.SPA_DAY] = ("death-menu-category-spa-day.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.JUNGLE_ADVENTURE] = ("death-menu-category-jungle-adventure.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.MY_FIRST_PET] = ("death-menu-category-my-first-pet.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.HIGH_SCHOOL_YEARS] = ("death-menu-category-high-school-years.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.LOVESTRUCK] = ("death-menu-category-lovestruck.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.GET_FAMOUS] = ("death-menu-category-get-famous.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.LIFE_AND_DEATH] = ("death-menu-category-life-and-death.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.ROYALTY_AND_LEGACY] = (
    "death-menu-category-royalty-and-legacy.xml", PACK_SPECIFIC_ID
)
SUBMENU_CATEGORIES[menu_categories.STRANGERVILLE] = ("death-menu-category-strangerville.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.TINY_LIVING] = ("death-menu-category-tiny-living.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.VAMPIRES] = ("death-menu-category-vampires.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.REALM_OF_MAGIC] = ("death-menu-category-realm-of-magic.xml", PACK_SPECIFIC_ID)
SUBMENU_CATEGORIES[menu_categories.ENCHANTED_BY_NATURE] = ("death-menu-category-enchanted-by-nature.xml", PACK_SPECIFIC_ID)

# The root and the categories directly under it; every other one is the category of a pack.
MAIN_CATEGORIES = (
    menu_categories.ROOT, menu_categories.ACCIDENTS, menu_categories.EMOTIONAL, menu_categories.NATURAL,
    menu_categories.PACK_SPECIFIC,
)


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
    """When the mod's sources are built, they give the interaction, every category with its SimData, and a table per language."""
    resources = menu_package.build_menu_resources(SOURCES)

    keys = {(resource.type_id, resource.instance_id) for resource in resources if resource.type_id != STRING_TABLE_TYPE}
    category_ids = menu_categories.CATEGORY_IDS.values()
    assert keys == {(0xE882D22F, interaction_registry.INTERACTION_ID)} | {
        (resource_type, category_id) for category_id in category_ids for resource_type in (CATEGORY_TYPE, SIMDATA_TYPE)
    }
    locales = [resource.instance_id >> 56 for resource in resources if resource.type_id == STRING_TABLE_TYPE]
    assert locales == list(string_table.LANGUAGE_BYTES.values())


def test_interaction_tuning_uses_the_script_class_as_a_cheat() -> None:
    """When the interaction tuning is read, it names an existing script class, as a cheat of the root category."""
    root = read_tuning("death-menu-interaction.xml")
    module_path = REPOSITORY / "src" / "{}.py".format(root.get("m").replace(".", "/"))
    module = ast.parse(module_path.read_text(encoding="utf-8"))

    assert root.get("c") in [node.name for node in module.body if isinstance(node, ast.ClassDef)]
    assert int(root.get("s")) == interaction_registry.INTERACTION_ID
    assert read_values(root)["cheat"] == "True"
    assert int(read_values(root)["category"]) == ROOT_CATEGORY_ID


def test_root_category_is_not_collapsible_and_has_no_parent() -> None:
    """When the root category tuning is read, it has the id the script looks up, no parent and is not collapsible."""
    root = read_tuning("death-menu-category.xml")

    assert int(root.get("s")) == ROOT_CATEGORY_ID
    assert read_values(root)["_collapsible"] == "False"
    assert "_parent" not in read_values(root)


def test_submenu_categories_have_the_ids_and_parents_the_script_expects() -> None:
    """When the submenu category tunings are read, each has the id of its constant, is not collapsible and has its parent."""
    for category, (file_name, parent_id) in SUBMENU_CATEGORIES.items():
        root = read_tuning(file_name)

        assert int(root.get("s")) == menu_categories.CATEGORY_IDS[category], file_name
        assert read_values(root)["_collapsible"] == "False", file_name
        assert int(read_values(root)["_parent"]) == parent_id, file_name


def test_menu_has_a_tuning_for_each_category_and_no_other() -> None:
    """When the tuning folder is read, it holds the interaction, the root category and one file per submenu category."""
    expected = {"death-menu-interaction.xml", "death-menu-category.xml"}
    expected.update(file_name for file_name, _ in SUBMENU_CATEGORIES.values())

    assert {path.name for path in (SOURCES / "tuning").glob("*.xml")} == expected
    assert set(SUBMENU_CATEGORIES) | {menu_categories.ROOT} == set(menu_categories.CATEGORY_IDS)


def test_main_categories_are_ordered_as_designed_in_ts4m_7() -> None:
    """When the display priorities of the four main categories are read, they follow the TS4M-7 order, the first being highest."""
    priorities = [
        int(read_values(read_tuning(SUBMENU_CATEGORIES[category][0]))["_display_priority"])
        for category in (
            menu_categories.ACCIDENTS, menu_categories.EMOTIONAL, menu_categories.NATURAL,
            menu_categories.PACK_SPECIFIC,
        )
    ]

    assert priorities == sorted(priorities, reverse=True)
    assert len(set(priorities)) == len(priorities)


def test_pack_categories_are_inside_pack_specific_with_equal_priority() -> None:
    """When the pack category tunings are read, each is inside Pack-specific and sets no priority of its own."""
    for category in set(menu_categories.CATEGORY_IDS) - set(MAIN_CATEGORIES):
        file_name, parent_id = SUBMENU_CATEGORIES[category]

        assert parent_id == PACK_SPECIFIC_ID, file_name
        assert "_display_priority" not in read_values(read_tuning(file_name)), file_name


@pytest.mark.parametrize(
    "language, expected",
    [
        ("en-us", [
            "Death", "Accidents", "Emotional", "Natural", "Pack-specific",
            "City Living", "Seasons", "Eco Lifestyle", "Snowy Escape", "Cottage Living", "For Rent", "Spa Day", "Jungle Adventure",
            "My First Pet", "High School Years", "Lovestruck",
            "Get Famous", "Life & Death", "Royalty & Legacy", "StrangerVille", "Tiny Living",
            "Vampires", "Realm of Magic", "Enchanted by Nature",
        ]),
        ("es-es", [
            "Muerte", "Accidentes", "Emocionales", "Naturales", "De packs",
            "Urbanitas", "Las Cuatro Estaciones", "Vida Ecológica", "Escapada en la Nieve", "Vida en el Pueblo", "Se Alquila",
            "Día de Spa", "Aventura en la Selva", "Mi Primera Mascota", "Años High School", "¡Viva el Amor!",
            "¡Rumbo a la Fama!", "Vida y Más Allá", "Dinastías y Linajes", "StrangerVille", "Minicasas",
            "Vampiros", "El Reino de la Magia", "Naturaleza Encantada",
        ]),
    ],
    ids=["english", "spanish"],
)
def test_category_names_leave_the_ellipsis_to_the_game(language: str, expected: List[str]) -> None:
    """When the names of the categories are read in a language, none has an ellipsis, because the game's menu already adds one."""
    strings_path = SOURCES / "strings" / (language + ".json")
    texts = {int(key, 0): text for key, text in json.loads(strings_path.read_text(encoding="utf-8")).items()}
    category_files = ["death-menu-category.xml"] + [file_name for file_name, _ in SUBMENU_CATEGORIES.values()]
    names = [texts[int(read_values(read_tuning(file_name))["_display_name"], 0)] for file_name in category_files]

    assert names == expected


def test_spanish_table_keeps_accents_and_opening_marks() -> None:
    """When the mod's sources are built, the Spanish table holds its accents, "ñ" and "¡" in UTF-8."""
    resources = menu_package.build_menu_resources(SOURCES)
    spanish = [resource for resource in resources if resource.type_id == STRING_TABLE_TYPE and resource.instance_id >> 56 == 0x13]

    for text in ("Electrocución", "Años High School", "Vergüenza", "¡Viva el Amor!"):
        assert text.encode("utf-8") in spanish[0].data, text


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
