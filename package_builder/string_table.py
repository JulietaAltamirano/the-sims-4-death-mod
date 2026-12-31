"""Encode string tables, the resources the game reads localized texts from."""

import struct
from typing import Mapping

from package_builder.package_writer import Resource


# The byte the game uses for each of its languages, by the name of the language's translation file.
LANGUAGE_BYTES = {
    "en-us": 0x00, "zh-cn": 0x01, "zh-tw": 0x02, "cs-cz": 0x03, "da-dk": 0x04, "nl-nl": 0x05,
    "fi-fi": 0x06, "fr-fr": 0x07, "de-de": 0x08, "it-it": 0x0B, "ja-jp": 0x0C, "ko-kr": 0x0D,
    "no-no": 0x0E, "pl-pl": 0x0F, "pt-br": 0x11, "ru-ru": 0x12, "es-es": 0x13, "sv-se": 0x15,
}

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
