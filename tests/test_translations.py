import json
from pathlib import Path
from typing import Dict

import pytest

from package_builder import menu_package


STRING_TABLE_TYPE = 0x220557DA
ENGLISH = {"0x00000001": "Test", "0x00000002": "Other"}


def write_sources(source_dir: Path, translations: Dict[str, Dict[str, str]]) -> None:
    """Write a package source folder with one interaction tuning and the given translation files."""
    (source_dir / "tuning").mkdir()
    (source_dir / "strings").mkdir()
    (source_dir / "tuning" / "interaction.xml").write_text('<I i="interaction" s="7" />', encoding="utf-8")
    for language, texts in translations.items():
        (source_dir / "strings" / (language + ".json")).write_text(json.dumps(texts), encoding="utf-8")


def test_each_translation_file_gives_the_table_of_its_language(tmp_path: Path) -> None:
    """When there are English and Spanish files, there is one table for each, with the same id and its language's byte."""
    write_sources(tmp_path, {"en-us": ENGLISH, "es-es": {"0x00000001": "Prueba", "0x00000002": "Otra"}})

    resources = menu_package.build_menu_resources(tmp_path)

    tables = [resource for resource in resources if resource.type_id == STRING_TABLE_TYPE]
    assert [table.instance_id >> 56 for table in tables] == [0x00, 0x13]
    assert len({table.instance_id & 0x00FFFFFFFFFFFFFF for table in tables}) == 1
    assert b"Prueba" in tables[1].data


@pytest.mark.parametrize(
    "translations, message",
    [
        ({"en-us": ENGLISH, "es-es": {"0x00000001": "Prueba"}}, "es-es.json lacks keys: 0x00000002"),
        ({"en-us": ENGLISH, "es-es": dict(ENGLISH, **{"0x00000003": "Más"})}, "es-es.json has extra keys: 0x00000003"),
        ({"en-us": ENGLISH, "es-es": dict(ENGLISH, **{"0x00000002": "  "})}, "es-es.json has blank texts in keys: 0x00000002"),
        ({"en-us": {"0x00000001": ""}}, "en-us.json has blank texts in keys: 0x00000001"),
        ({"en-us": ENGLISH, "es-ar": ENGLISH}, "not named after a language of the game: es-ar"),
        ({"es-es": ENGLISH}, "en-us.json is missing"),
    ],
    ids=["missing-key", "extra-key", "blank-text", "blank-english-text", "unknown-language", "no-english"],
)
def test_wrong_translation_stops_the_build(tmp_path: Path, translations: Dict[str, Dict[str, str]], message: str) -> None:
    """When a translation is incomplete, of an unknown language or without English, the build fails and names the problem."""
    write_sources(tmp_path, translations)

    with pytest.raises(RuntimeError, match=message):
        menu_package.build_menu_resources(tmp_path)
