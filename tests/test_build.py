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


def write_documents(project_root: Path) -> None:
    """Write the documents of the download into a project under test."""
    for name in build.DOCUMENT_NAMES:
        (project_root / name).write_text("Contents of {}\n".format(name), encoding="utf-8")


def write_old_outputs(project_root: Path) -> None:
    """Write the three outputs of an earlier build into a project under test."""
    (project_root / "dist").mkdir()
    for name in (build.ARCHIVE_NAME, build.PACKAGE_NAME, build.DOWNLOAD_NAME):
        (project_root / "dist" / name).write_bytes(b"old output")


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


def test_main_rejects_other_python_versions_and_removes_old_outputs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the build runs on Python 3.8 with old outputs present, it exits with an error and removes them all."""
    write_old_outputs(tmp_path)
    monkeypatch.setattr(build.sys, "version_info", (3, 8, 0))

    with pytest.raises(SystemExit, match="Python 3.7.x is required"):
        build.main(tmp_path)

    assert list((tmp_path / "dist").iterdir()) == []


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
    write_documents(tmp_path)

    build.main(tmp_path)
    removed_source.unlink()
    build.main(tmp_path)

    with zipfile.ZipFile(str(tmp_path / "dist" / build.ARCHIVE_NAME)) as archive:
        assert archive.namelist() == ["death_menu/__init__.pyc"]


def test_main_builds_the_package_and_the_download_next_to_the_archive(tmp_path: Path) -> None:
    """When the mod is built, dist holds the archive, a package with the resources of the sources, the download, and no temporary file."""
    write_source(tmp_path / "src", "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    copy_package_sources(tmp_path)
    write_documents(tmp_path)
    expected_path = tmp_path / "expected.package"
    package_writer.write_package(expected_path, menu_package.build_menu_resources(tmp_path / "package"))

    build.main(tmp_path)

    output_names = sorted(path.name for path in (tmp_path / "dist").iterdir())
    assert output_names == [build.PACKAGE_NAME, build.ARCHIVE_NAME, build.DOWNLOAD_NAME]
    assert (tmp_path / "dist" / build.PACKAGE_NAME).read_bytes() == expected_path.read_bytes()


def test_download_holds_the_built_files_and_the_documents_at_its_root(tmp_path: Path) -> None:
    """When the mod is built, the download has only the two mod files and the two documents, with no folder and the same bytes."""
    write_source(tmp_path / "src", "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    copy_package_sources(tmp_path)
    write_documents(tmp_path)

    build.main(tmp_path)

    expected_contents = {name: (tmp_path / "dist" / name).read_bytes() for name in (build.ARCHIVE_NAME, build.PACKAGE_NAME)}
    expected_contents.update({name: (tmp_path / name).read_bytes() for name in ("README.md", "LICENSE")})
    with zipfile.ZipFile(str(tmp_path / "dist" / build.DOWNLOAD_NAME)) as download:
        assert sorted(download.namelist()) == sorted(expected_contents)
        assert {name: download.read(name) for name in download.namelist()} == expected_contents


@pytest.mark.parametrize("missing_name", ["README.md", "LICENSE"])
def test_main_leaves_no_output_when_a_document_is_missing(tmp_path: Path, missing_name: str) -> None:
    """When a document of the download is missing and there are old outputs, the build fails naming it and leaves no output."""
    write_source(tmp_path / "src", "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    copy_package_sources(tmp_path)
    write_documents(tmp_path)
    (tmp_path / missing_name).unlink()
    write_old_outputs(tmp_path)

    with pytest.raises(RuntimeError, match="{} is missing".format(missing_name)):
        build.main(tmp_path)

    assert list((tmp_path / "dist").iterdir()) == []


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
