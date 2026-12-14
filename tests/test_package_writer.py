import struct
import zlib
from pathlib import Path
from typing import List

from package_builder import package_writer


ENTRY_FORMAT = "<IIIIIIIHH"


def read_package(package_path: Path) -> List[package_writer.Resource]:
    """Read every resource back by following the header and the index."""
    data = package_path.read_bytes()
    entry_count = struct.unpack_from("<I", data, 36)[0]
    index_size = struct.unpack_from("<I", data, 44)[0]
    index_position = struct.unpack_from("<Q", data, 64)[0]
    assert index_position + index_size == len(data)

    resources = []
    for number in range(entry_count):
        offset = index_position + 4 + number * struct.calcsize(ENTRY_FORMAT)
        type_id, group_id, high, low, position, stored_size, size, compression, _ = struct.unpack_from(ENTRY_FORMAT, data, offset)
        assert compression == 0x5A42
        content = zlib.decompress(data[position:position + (stored_size & 0x7FFFFFFF)])
        assert len(content) == size
        resources.append(package_writer.Resource(type_id, group_id, (high << 32) | low, content))
    return resources


def test_written_resources_keep_their_keys_and_bytes(tmp_path: Path) -> None:
    """When resources are written and read back, each keeps its type, group, 64-bit instance and bytes."""
    resources = [
        package_writer.Resource(0xE882D22F, 0, 0xDC5CFE205ADC7B48, b"<I>interaction</I>"),
        package_writer.Resource(0x220557DA, 0x80000000, 0x0000000000000001, b"STBL" + b"\0" * 64),
    ]
    package_path = tmp_path / "Test.package"

    package_writer.write_package(package_path, resources)

    assert read_package(package_path) == resources


def test_header_matches_what_the_game_expects(tmp_path: Path) -> None:
    """When a package is written, its header has the DBPF magic, version 2.1 and index version 3."""
    package_path = tmp_path / "Test.package"

    package_writer.write_package(package_path, [package_writer.Resource(1, 0, 2, b"data")])

    header = package_path.read_bytes()[:96]
    assert struct.unpack_from("<4sII", header) == (b"DBPF", 2, 1)
    assert struct.unpack_from("<I", header, 60) == (3,)


def test_existing_package_is_replaced(tmp_path: Path) -> None:
    """When a package already exists, writing leaves only the new resources."""
    package_path = tmp_path / "Test.package"
    package_writer.write_package(package_path, [package_writer.Resource(1, 0, 2, b"old " * 100)])

    package_writer.write_package(package_path, [package_writer.Resource(3, 0, 4, b"new")])

    assert read_package(package_path) == [package_writer.Resource(3, 0, 4, b"new")]
