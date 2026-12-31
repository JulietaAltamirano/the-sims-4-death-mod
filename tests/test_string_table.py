import struct
from typing import Dict

import pytest

from package_builder import string_table


HEADER_FORMAT = "<4sHBQ2xI"


def read_strings(data: bytes) -> Dict[int, str]:
    """Decode the entries of a string table, checking that nothing is left over."""
    entry_count = struct.unpack_from(HEADER_FORMAT, data)[3]
    offset = struct.calcsize(HEADER_FORMAT)
    strings = {}
    for _ in range(entry_count):
        key, _, length = struct.unpack_from("<IBH", data, offset)
        offset += struct.calcsize("<IBH")
        strings[key] = data[offset:offset + length].decode("utf-8")
        offset += length
    assert offset == len(data)
    return strings


def test_table_keeps_every_text_by_its_key() -> None:
    """When a table with two texts is built, decoding it gives the same keys and texts."""
    strings = {0x8A1B2C3D: "Death...", 0x00000001: "Test option"}

    resource = string_table.build_string_table(string_table.LANGUAGE_BYTES["en-us"], 1, strings)

    assert read_strings(resource.data) == strings


def test_header_counts_bytes_and_one_terminator_per_text() -> None:
    """When a text has a non-ASCII character, the header counts its bytes plus one terminator per text."""
    resource = string_table.build_string_table(string_table.LANGUAGE_BYTES["en-us"], 1, {1: "é", 2: "ab"})

    assert struct.unpack_from(HEADER_FORMAT, resource.data) == (b"STBL", 5, 0, 2, 6)
    assert read_strings(resource.data) == {1: "é", 2: "ab"}


@pytest.mark.parametrize(
    "locale, instance_id",
    [(string_table.LANGUAGE_BYTES["en-us"], 0x0022334455667788), (string_table.LANGUAGE_BYTES["es-es"], 0x1322334455667788)],
    ids=["english", "spanish"],
)
def test_resource_key_states_the_language_in_the_top_byte(locale: int, instance_id: int) -> None:
    """When a table is built for a language, its key has the custom group and that locale in the top byte."""
    resource = string_table.build_string_table(locale, 0xFF22334455667788, {})

    assert (resource.type_id, resource.group_id, resource.instance_id) == (0x220557DA, 0x80000000, instance_id)


def test_each_language_of_the_game_has_its_own_byte() -> None:
    """When the languages are listed, there are the game's 18, and no two share a byte."""
    assert len(string_table.LANGUAGE_BYTES) == 18
    assert len(set(string_table.LANGUAGE_BYTES.values())) == 18
