"""Write The Sims 4 package files, which use the DBPF 2.1 format."""

import struct
import zlib
from pathlib import Path
from typing import NamedTuple, Sequence


_HEADER_SIZE = 96
_INDEX_MINOR_VERSION = 3
_ZLIB_COMPRESSION = 0x5A42
# Set on the stored size of an index entry to say that the compression fields follow it.
_EXTENDED_ENTRY = 0x80000000


# Class responsibility: Identify one resource of a package and hold its uncompressed bytes.
class Resource(NamedTuple):
    type_id: int
    group_id: int
    instance_id: int
    data: bytes


def write_package(package_path: Path, resources: Sequence[Resource]) -> None:
    """Write the resources to a package file, replacing any existing one."""
    body = bytearray()
    # The leading flags say which key parts all entries share; none, so each entry states its whole key.
    index = bytearray(struct.pack("<I", 0))
    for resource in resources:
        stored = zlib.compress(resource.data)
        index += _index_entry(resource, _HEADER_SIZE + len(body), len(stored))
        body += stored

    header = _header(len(resources), len(index), _HEADER_SIZE + len(body))
    package_path.write_bytes(header + body + index)


def _header(entry_count: int, index_size: int, index_position: int) -> bytes:
    """Build the fixed-size header that points to the index."""
    header = bytearray(_HEADER_SIZE)
    struct.pack_into("<4sII", header, 0, b"DBPF", 2, 1)
    struct.pack_into("<I", header, 36, entry_count)
    struct.pack_into("<I", header, 44, index_size)
    struct.pack_into("<I", header, 60, _INDEX_MINOR_VERSION)
    struct.pack_into("<Q", header, 64, index_position)
    return bytes(header)


def _index_entry(resource: Resource, position: int, stored_size: int) -> bytes:
    """Describe the key of one resource, where it is stored and how to read it."""
    return struct.pack(
        "<IIIIIIIHH",
        resource.type_id, resource.group_id, resource.instance_id >> 32, resource.instance_id & 0xFFFFFFFF,
        position, stored_size | _EXTENDED_ENTRY, len(resource.data), _ZLIB_COMPRESSION, 1,
    )
