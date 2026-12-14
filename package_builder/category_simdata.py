"""Encode the SimData that the game's client needs to draw a pie menu category."""

import struct
from typing import Dict, NamedTuple, Tuple

from package_builder.package_writer import Resource


_SIMDATA_TYPE = 0x545AC67A
# The group, schema hash and layout are those of the game's own category SimData.
_CATEGORY_GROUP = 0x00E9D967
_SCHEMA_HASH = 0xE2EAA141
_SCHEMA_NAME = "PieMenuCategory"
_VERSION = 0x101
_NULL_OFFSET = -0x80000000

_TABLE_AT, _ROW_AT, _SCHEMA_AT, _COLUMNS_AT, _STRINGS_AT = 32, 64, 128, 152, 312
_ROW_SIZE, _COLUMN_SIZE = 64, 20
_BOOL, _INT32, _INT64, _OBJECT, _VECTOR, _TABLE_REFERENCE, _RESOURCE_KEY, _STRING_KEY = 0, 6, 8, 13, 14, 18, 19, 20

# Name, data type and position within the row of each column, in the game's order: by name hash.
_COLUMNS = (
    ("_parent", _TABLE_REFERENCE, 32),
    ("_special_category", _INT64, 40),
    ("_collapsible", _BOOL, 0),
    ("_display_priority", _INT32, 8),
    ("_icon", _RESOURCE_KEY, 16),
    ("_display_name", _STRING_KEY, 4),
    ("mood_overrides", _VECTOR, 52),
    ("always_show_disabled_interactions", _BOOL, 48),
)


# Class responsibility: Hold the values of a pie menu category that the game's client reads.
class Category(NamedTuple):
    name: str
    instance_id: int
    display_name_key: int
    collapsible: bool
    display_priority: int
    parent_id: int


def build_category_simdata(category: Category) -> Resource:
    """Build the SimData resource that goes with the tuning of a category."""
    strings, positions = _string_section(category.name)
    data = _header() + _table(category.name, positions) + _row(category) + _schema(positions) + strings
    return Resource(_SIMDATA_TYPE, _CATEGORY_GROUP, category.instance_id, data)


def name_hash(name: str) -> int:
    """Return the FNV-1 32 hash of the lowercase name, which SimData stores next to every name."""
    value = 0x811C9DC5
    for byte in name.lower().encode("utf-8"):
        value = ((value * 0x01000193) & 0xFFFFFFFF) ^ byte
    return value


def _string_section(table_name: str) -> Tuple[bytes, Dict[str, int]]:
    """Lay out the names at the end of the resource and return the position of each one."""
    names = sorted(column for column, _, _ in _COLUMNS) + [_SCHEMA_NAME, table_name]
    section = bytearray()
    positions = {}
    for name in names:
        positions[name] = _STRINGS_AT + len(section)
        section += name.encode("utf-8") + b"\0"
    return bytes(section), positions


# Every offset in the format is counted from the position of the field that holds it.
def _header() -> bytes:
    """Build the header: one table and one schema, and where they start."""
    return struct.pack("<4sIiiiiII", b"DATA", _VERSION, _TABLE_AT - 8, 1, _SCHEMA_AT - 16, 1, 0, 0)


def _table(table_name: str, positions: Dict[str, int]) -> bytes:
    """Describe the table, which holds the category as its only row."""
    return struct.pack(
        "<iIiIIiII",
        positions[table_name] - _TABLE_AT, name_hash(table_name), _SCHEMA_AT - (_TABLE_AT + 8),
        _OBJECT, _ROW_SIZE, _ROW_AT - (_TABLE_AT + 20), 1, 0,
    )


def _row(category: Category) -> bytes:
    """Build the row with the values of the category; it has no icon, mood overrides or special kind."""
    return struct.pack(
        "<?3xIi4x16xQq?3xiI4x",
        category.collapsible, category.display_name_key, category.display_priority,
        category.parent_id, 0, False, _NULL_OFFSET, 0,
    )


def _schema(positions: Dict[str, int]) -> bytes:
    """Describe the columns of the row."""
    schema = bytearray(struct.pack(
        "<iIIIiI",
        positions[_SCHEMA_NAME] - _SCHEMA_AT, name_hash(_SCHEMA_NAME), _SCHEMA_HASH,
        _ROW_SIZE, _COLUMNS_AT - (_SCHEMA_AT + 16), len(_COLUMNS),
    ))
    for index, (name, data_type, row_offset) in enumerate(_COLUMNS):
        column_at = _COLUMNS_AT + index * _COLUMN_SIZE
        schema += struct.pack(
            "<iIHHIi", positions[name] - column_at, name_hash(name), data_type, 0, row_offset, _NULL_OFFSET
        )
    return bytes(schema)
