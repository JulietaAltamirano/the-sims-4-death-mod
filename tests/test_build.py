import importlib.util
import marshal
import py_compile
import zipfile
from pathlib import Path

import pytest


BUILD_SCRIPT = Path(__file__).resolve().parents[1] / "build.py"
BUILD_SPEC = importlib.util.spec_from_file_location("build", str(BUILD_SCRIPT))
build = importlib.util.module_from_spec(BUILD_SPEC)
BUILD_SPEC.loader.exec_module(build)


def write_source(source_dir: Path, relative_path: str, contents: str) -> Path:
    """Write a source file under source_dir and return its path."""
    source_path = source_dir / relative_path
    source_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_text(contents, encoding="utf-8")
    return source_path


def test_archive_contains_only_relative_pyc_files_with_expected_magic(tmp_path: Path) -> None:
    """When a package with a subfolder is built, the archive holds only compressed, relative .pyc files with the game's magic."""
    source_dir = tmp_path / "src"
    build_dir = tmp_path / "build"
    archive_path = tmp_path / "dist" / "DeathMenu.ts4script"
    write_source(source_dir, "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    write_source(source_dir, "death_menu/core/logic.py", "VALUE = 1\n")

    build.clean_build(build_dir)
    build.compile_sources(source_dir, build_dir)
    build.verify_bytecode(build_dir)
    build.create_archive(build_dir, archive_path)

    with zipfile.ZipFile(str(archive_path)) as archive:
        names = sorted(archive.namelist())
        assert names == ["death_menu/__init__.pyc", "death_menu/core/logic.pyc"]
        for name in names:
            assert archive.read(name)[:4] == build.GAME_BYTECODE_MAGIC
            assert archive.getinfo(name).compress_type == zipfile.ZIP_DEFLATED
        code = marshal.loads(archive.read("death_menu/core/logic.pyc")[16:])
        assert code.co_filename == "death_menu/core/logic.py"


def test_main_rejects_other_python_versions_and_removes_old_archive(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the build runs on Python 3.8 with an old archive present, it exits with an error and removes that archive."""
    archive_path = tmp_path / "dist" / build.ARCHIVE_NAME
    archive_path.parent.mkdir()
    archive_path.write_bytes(b"old archive")
    monkeypatch.setattr(build.sys, "version_info", (3, 8, 0))

    with pytest.raises(SystemExit, match="Python 3.7.x is required"):
        build.main(tmp_path)

    assert not archive_path.exists()


def test_main_does_not_leave_archive_when_source_fails_to_compile(tmp_path: Path) -> None:
    """When a source has a syntax error, the build raises a compile error and leaves no archive."""
    source_dir = tmp_path / "src"
    write_source(source_dir, "death_menu/broken.py", "def broken(\n")
    archive_path = tmp_path / "dist" / build.ARCHIVE_NAME

    with pytest.raises(py_compile.PyCompileError):
        build.main(tmp_path)

    assert not archive_path.exists()


def test_verify_bytecode_rejects_wrong_magic_number(tmp_path: Path) -> None:
    """When a .pyc file has another magic number, verification raises a RuntimeError."""
    build_dir = tmp_path / "build"
    build_dir.mkdir()
    (build_dir / "invalid.pyc").write_bytes(b"bad!" + b"\0" * 12)

    with pytest.raises(RuntimeError, match="Invalid Python bytecode magic number"):
        build.verify_bytecode(build_dir)


def test_main_drops_removed_modules_from_next_archive(tmp_path: Path) -> None:
    """When a source is deleted and the mod is built again, the new archive no longer contains its module."""
    source_dir = tmp_path / "src"
    write_source(source_dir, "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    removed_source = write_source(source_dir, "death_menu/removed.py", "VALUE = 1\n")

    build.main(tmp_path)
    removed_source.unlink()
    build.main(tmp_path)

    with zipfile.ZipFile(str(tmp_path / "dist" / build.ARCHIVE_NAME)) as archive:
        assert archive.namelist() == ["death_menu/__init__.pyc"]

