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


def writeSource(sourceDir, relativePath, contents):
    sourcePath = sourceDir / relativePath
    sourcePath.parent.mkdir(parents=True, exist_ok=True)
    sourcePath.write_text(contents, encoding="utf-8")
    return sourcePath


def test_archiveContainsOnlyRelativePycFilesWithExpectedMagic(tmp_path):
    sourceDir = tmp_path / "src"
    buildDir = tmp_path / "build"
    archivePath = tmp_path / "dist" / "DeathMenu.ts4script"
    writeSource(sourceDir, "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    writeSource(sourceDir, "death_menu/core/logic.py", "VALUE = 1\n")

    build.cleanBuild(buildDir)
    build.compileSources(sourceDir, buildDir)
    build.verifyBytecode(buildDir)
    build.createArchive(buildDir, archivePath)

    with zipfile.ZipFile(str(archivePath)) as archive:
        names = sorted(archive.namelist())
        assert names == ["death_menu/__init__.pyc", "death_menu/core/logic.pyc"]
        for name in names:
            assert archive.read(name)[:4] == build.GAME_BYTECODE_MAGIC
            assert archive.getinfo(name).compress_type == zipfile.ZIP_DEFLATED
        code = marshal.loads(archive.read("death_menu/core/logic.pyc")[16:])
        assert code.co_filename == "death_menu/core/logic.py"


def test_mainRejectsOtherPythonVersionsAndRemovesOldArchive(tmp_path, monkeypatch):
    archivePath = tmp_path / "dist" / build.ARCHIVE_NAME
    archivePath.parent.mkdir()
    archivePath.write_bytes(b"old archive")
    monkeypatch.setattr(build.sys, "version_info", (3, 8, 0))

    with pytest.raises(SystemExit, match="Python 3.7.x is required"):
        build.main(tmp_path)

    assert not archivePath.exists()


def test_mainDoesNotLeaveArchiveWhenSourceFailsToCompile(tmp_path):
    sourceDir = tmp_path / "src"
    writeSource(sourceDir, "death_menu/broken.py", "def broken(\n")
    archivePath = tmp_path / "dist" / build.ARCHIVE_NAME

    with pytest.raises(py_compile.PyCompileError):
        build.main(tmp_path)

    assert not archivePath.exists()


def test_verifyBytecodeRejectsWrongMagicNumber(tmp_path):
    buildDir = tmp_path / "build"
    buildDir.mkdir()
    (buildDir / "invalid.pyc").write_bytes(b"bad!" + b"\0" * 12)

    with pytest.raises(RuntimeError, match="Invalid Python bytecode magic number"):
        build.verifyBytecode(buildDir)


def test_mainDropsRemovedModulesFromNextArchive(tmp_path):
    sourceDir = tmp_path / "src"
    writeSource(sourceDir, "death_menu/__init__.py", 'MOD_VERSION = "0.1.0"\n')
    removedSource = writeSource(sourceDir, "death_menu/removed.py", "VALUE = 1\n")

    build.main(tmp_path)
    removedSource.unlink()
    build.main(tmp_path)

    with zipfile.ZipFile(str(tmp_path / "dist" / build.ARCHIVE_NAME)) as archive:
        assert archive.namelist() == ["death_menu/__init__.pyc"]

