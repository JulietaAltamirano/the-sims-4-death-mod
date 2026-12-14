"""Encode string tables, the resources the game reads localized texts from."""

import struct
from typing import Mapping

from package_builder.package_writer import Resource


ENGLISH_LOCALE = 0x00

_STRING_TABLE_TYPE = 0x220557DA
# The group that custom content uses for its string tables.
_STRING_TABLE_GROUP = 0x80000000
_VERSION = 5


def build_string_table(locale: int, table_id: int, strings: Mapping[int, str]) -> Resource:
    """Build the resource that holds the texts of one language, indexed by string key."""
    entries = bytearray()
    text_size = 0
    for key, text in strings.items():
        encoded = text.encode("utf-8")
        entries += struct.pack("<IBH", key, 0, len(encoded)) + encoded
        # The game counts each text with the terminator it adds when it loads the table.
        text_size += len(encoded) + 1

    header = struct.pack("<4sHBQ2xI", b"STBL", _VERSION, 0, len(strings), text_size)
    # The highest byte of the instance tells the game which language the table holds.
    instance_id = (locale << 56) | (table_id & 0x00FFFFFFFFFFFFFF)
    return Resource(_STRING_TABLE_TYPE, _STRING_TABLE_GROUP, instance_id, header + bytes(entries))
