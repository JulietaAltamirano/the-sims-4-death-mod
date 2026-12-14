import struct
from typing import Any, Dict, Tuple

import pytest

from package_builder import category_simdata


CATEGORY = category_simdata.Category(
    name="ts4m_Test_Category",
    instance_id=0x89C08265A008D7B8,
    display_name_key=0x8A1B2C3D,
    collapsible=False,
    display_priority=5,
    parent_id=0x89C08265A008D7B9,
)


def follow(data: bytes, position: int) -> int:
    """Return the position that the relative offset stored at position points to."""
    return position + struct.unpack_from("<i", data, position)[0]


def read_name(data: bytes, position: int) -> str:
    """Return the null-terminated name that the offset at position points to."""
    start = follow(data, position)
    return data[start:data.index(b"\0", start)].decode("utf-8")


def read_columns(data: bytes) -> Dict[str, Tuple[int, int]]:
    """Return the data type and position within the row of every column, in stored order."""
    schema_at = follow(data, 16)
    columns_at = follow(data, schema_at + 16)
    column_count = struct.unpack_from("<I", data, schema_at + 20)[0]
    columns = {}
    for index in range(column_count):
        column_at = columns_at + index * 20
        data_type, _, row_offset = struct.unpack_from("<HHI", data, column_at + 8)
        columns[read_name(data, column_at)] = (data_type, row_offset)
    return columns


def read_value(data: bytes, column: str, value_format: str) -> Any:
    """Read one value of the category row, located through its column."""
    table_at = follow(data, 8)
    row_at = follow(data, table_at + 20)
    return struct.unpack_from(value_format, data, row_at + read_columns(data)[column][1])[0]


@pytest.mark.parametrize(
    "column, value_format, expected",
    [
        ("_display_name", "<I", CATEGORY.display_name_key),
        ("_display_priority", "<i", CATEGORY.display_priority),
        ("_collapsible", "<?", False),
        ("_parent", "<Q", CATEGORY.parent_id),
        ("_special_category", "<q", 0),
        ("always_show_disabled_interactions", "<?", False),
    ],
)
def test_row_holds_the_category_values(column: str, value_format: str, expected: Any) -> None:
    """When a category is encoded, reading each column of its row gives the category's value."""
    data = category_simdata.build_category_simdata(CATEGORY).data

    assert read_value(data, column, value_format) == expected


def test_table_is_named_after_the_tuning() -> None:
    """When a category is encoded, its table carries the tuning name and that name's hash."""
    data = category_simdata.build_category_simdata(CATEGORY).data

    table_at = follow(data, 8)

    assert read_name(data, table_at) == CATEGORY.name
    assert struct.unpack_from("<I", data, table_at + 4)[0] == category_simdata.name_hash(CATEGORY.name)


def test_columns_are_stored_by_name_hash() -> None:
    """When a category is encoded, its eight columns are ordered by name hash, as the game stores them."""
    data = category_simdata.build_category_simdata(CATEGORY).data

    names = list(read_columns(data))

    assert len(names) == 8
    assert names == sorted(names, key=category_simdata.name_hash)


def test_resource_key_pairs_the_simdata_with_its_tuning() -> None:
    """When a category is encoded, the resource has the SimData type, category group and tuning id."""
    resource = category_simdata.build_category_simdata(CATEGORY)

    assert (resource.type_id, resource.group_id, resource.instance_id) == (0x545AC67A, 0x00E9D967, CATEGORY.instance_id)


@pytest.mark.parametrize("name, stored", [("PieMenuCategory", 0xDB21ADCC), ("pieMenuCategory_Death", 0x3F325103)])
def test_name_hash_matches_the_game(name: str, stored: int) -> None:
    """When a name from the game's SimData is hashed, the result is the hash the game stored for it."""
    assert category_simdata.name_hash(name) == stored
