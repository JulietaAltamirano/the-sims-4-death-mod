"""Build DeathMenu.ts4script from the sources under src/."""

import os
import py_compile
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Optional


ARCHIVE_NAME = "DeathMenu.ts4script"
# Fixed to what the game loads (docs/internals.md), not taken from the interpreter running the build.
GAME_BYTECODE_MAGIC = bytes.fromhex("420d0d0a")


def check_python_version() -> None:
    """Exit with an error unless running on Python 3.7."""
    if sys.version_info[:2] != (3, 7):
        raise SystemExit(
            "Python 3.7.x is required to build the mod; running {}.{}.{}.".format(
                sys.version_info[0], sys.version_info[1], sys.version_info[2]
            )
        )


def remove_archive(archive_path: Path) -> None:
    """Delete the archive, if any, so a failed build leaves no old one."""
    try:
        archive_path.unlink()
    except FileNotFoundError:
        pass


def clean_build(build_dir: Path) -> None:
    """Delete the build folder so removed modules are not packaged."""
    if build_dir.exists():
        shutil.rmtree(str(build_dir))


def compile_sources(source_dir: Path, build_dir: Path) -> None:
    """Compile the sources into build_dir, keeping their folder layout."""
    source_files = sorted(source_dir.rglob("*.py"))
    if not source_files:
        raise RuntimeError("No Python source files found under {}.".format(source_dir))

    for source_file in source_files:
        relative_path = source_file.relative_to(source_dir)
        bytecode_path = (build_dir / relative_path).with_suffix(".pyc")
        bytecode_path.parent.mkdir(parents=True, exist_ok=True)
        py_compile.compile(
            str(source_file),
            cfile=str(bytecode_path),
            dfile=relative_path.as_posix(),
            doraise=True,
        )


def verify_bytecode(build_dir: Path) -> None:
    """Fail unless all compiled files have the game's magic number."""
    bytecode_files = sorted(build_dir.rglob("*.pyc"))
    if not bytecode_files:
        raise RuntimeError("No compiled Python bytecode found under {}.".format(build_dir))

    for bytecode_file in bytecode_files:
        with bytecode_file.open("rb") as compiled_file:
            actual_magic = compiled_file.read(len(GAME_BYTECODE_MAGIC))
        if actual_magic != GAME_BYTECODE_MAGIC:
            raise RuntimeError("Invalid Python bytecode magic number in {}.".format(bytecode_file))


def create_archive(build_dir: Path, archive_path: Path) -> None:
    """Package the compiled files into the archive at archive_path.

    It is written to a temporary file first, so an interrupted build
    never leaves a partial archive.
    """
    bytecode_files = sorted(build_dir.rglob("*.pyc"))
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = tempfile.NamedTemporaryFile(
        prefix="{}.".format(archive_path.name),
        suffix=".tmp",
        dir=str(archive_path.parent),
        delete=False,
    )
    temporary_path = Path(temporary_file.name)
    temporary_file.close()

    try:
        with zipfile.ZipFile(
            str(temporary_path), "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for bytecode_file in bytecode_files:
                archive.write(
                    str(bytecode_file),
                    arcname=bytecode_file.relative_to(build_dir).as_posix(),
                )
        os.replace(str(temporary_path), str(archive_path))
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def main(project_root: Optional[Path] = None) -> None:
    """Build the mod in project_root, by default this script's folder."""
    if project_root is None:
        project_root = Path(__file__).resolve().parent
    else:
        project_root = Path(project_root)

    archive_path = project_root / "dist" / ARCHIVE_NAME
    remove_archive(archive_path)
    check_python_version()

    build_dir = project_root / "build"
    clean_build(build_dir)
    compile_sources(project_root / "src", build_dir)
    verify_bytecode(build_dir)
    create_archive(build_dir, archive_path)
    print("Built dist/{}.".format(ARCHIVE_NAME))


if __name__ == "__main__":
    main()
