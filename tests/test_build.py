import importlib.util
import marshal
import py_compile
import shutil
import zipfile
from pathlib import Path

import pytest

from package_builder import menu_package
from package_builder import package_writer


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


def copy_package_sources(project_root: Path) -> None:
    """Copy the mod's tuning and strings into a project under test."""
    shutil.copytree(str(BUILD_SCRIPT.parent / "package"), str(project_root / "package"))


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
    """When the build runs on Python 3.8 with old outputs present, it exits with an error and removes both."""
    old_outputs = [tmp_path / "dist" / name for name in (build.ARCHIVE_NAME, build.PACKAGE_NAME)]
    (tmp_path / "dist").mkdir()
    for output_path in old_outputs:
        output_path.write_bytes(b"old output")
    monkeypatch.setattr(build.sys, "version_info", (3, 8, 0))

    with pytest.raises(SystemExit, match="Python 3.7.x is required"):
        build.main(tmp_path)

    assert not any(output_path.exists() for output_path in old_outputs)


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
    copy_package_sources(tmp_path)

    build.main(tmp_path)
    removed_source.unlink()
    build.main(tmp_path)

    with zipfile.ZipFile(str(tmp_path / "dist" / build.ARCHIVE_NAME)) as archive:
        assert archive.namelist() == ["death_menu/__init__.pyc"]


def test_main_builds_the_package_next_to_the_archive(tmp_path: Path) -> None:
    """When the mod is built, dist holds the archive and a package with the resources of the sources, and no temporary file."""
    write_source(tmp_path / "src", "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    copy_package_sources(tmp_path)
    expected_path = tmp_path / "expected.package"
    package_writer.write_package(expected_path, menu_package.build_menu_resources(tmp_path / "package"))

    build.main(tmp_path)

    assert sorted(path.name for path in (tmp_path / "dist").iterdir()) == [build.PACKAGE_NAME, build.ARCHIVE_NAME]
    assert (tmp_path / "dist" / build.PACKAGE_NAME).read_bytes() == expected_path.read_bytes()


def test_main_writes_no_output_when_the_package_sources_are_missing(tmp_path: Path) -> None:
    """When there is no tuning to package, the build fails and leaves neither the archive nor the package."""
    write_source(tmp_path / "src", "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')

    with pytest.raises(RuntimeError, match="No tuning files"):
        build.main(tmp_path)

    assert not (tmp_path / "dist").exists()


def test_failed_write_leaves_the_previous_file_untouched(tmp_path: Path) -> None:
    """When writing a replacement fails halfway, the previous file is unchanged and the temporary one is removed."""
    output_path = tmp_path / "DeathMenu.package"
    output_path.write_bytes(b"previous")

    with pytest.raises(OSError, match="disk full"):
        with build.replacing_file(output_path) as temporary_path:
            temporary_path.write_bytes(b"partial")
            raise OSError("disk full")

    assert [path.name for path in tmp_path.iterdir()] == ["DeathMenu.package"]
    assert output_path.read_bytes() == b"previous"
