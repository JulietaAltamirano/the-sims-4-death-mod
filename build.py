"""Build DeathMenu.ts4script from src/, DeathMenu.package from package/, and the download zip with both."""

import contextlib
import os
import py_compile
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Generator, Optional, Sequence

from package_builder import menu_package
from package_builder import package_writer


ARCHIVE_NAME = "DeathMenu.ts4script"
PACKAGE_NAME = "DeathMenu.package"
DOWNLOAD_NAME = "DeathMenu.zip"
DOCUMENT_NAMES = ("README.md", "LICENSE")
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


def remove_output(output_path: Path) -> None:
    """Delete a built file, if any, so a failed build leaves no old one."""
    try:
        output_path.unlink()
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


@contextlib.contextmanager
def replacing_file(output_path: Path) -> Generator[Path, None, None]:
    """Yield a temporary path that replaces output_path only if writing it succeeds.

    An interrupted build therefore never leaves a partial file.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = tempfile.NamedTemporaryFile(
        prefix="{}.".format(output_path.name),
        suffix=".tmp",
        dir=str(output_path.parent),
        delete=False,
    )
    temporary_path = Path(temporary_file.name)
    temporary_file.close()

    try:
        yield temporary_path
        os.replace(str(temporary_path), str(output_path))
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def check_documents(document_paths: Sequence[Path]) -> None:
    """Fail unless all the documents of the download exist."""
    for document_path in document_paths:
        if not document_path.is_file():
            raise RuntimeError("{} is missing, and the download needs it.".format(document_path))


def create_archive(build_dir: Path, archive_path: Path) -> None:
    """Package the compiled files into the archive at archive_path."""
    bytecode_files = sorted(build_dir.rglob("*.pyc"))
    with replacing_file(archive_path) as temporary_path:
        with zipfile.ZipFile(
            str(temporary_path), "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for bytecode_file in bytecode_files:
                archive.write(
                    str(bytecode_file),
                    arcname=bytecode_file.relative_to(build_dir).as_posix(),
                )


def create_package(resources: Sequence[package_writer.Resource], package_path: Path) -> None:
    """Write the resources to the package at package_path."""
    with replacing_file(package_path) as temporary_path:
        package_writer.write_package(temporary_path, resources)


def create_download(file_paths: Sequence[Path], download_path: Path) -> None:
    """Write the files to the zip at download_path, all at its root."""
    with replacing_file(download_path) as temporary_path:
        with zipfile.ZipFile(
            str(temporary_path), "w", compression=zipfile.ZIP_DEFLATED
        ) as download:
            for file_path in file_paths:
                # No folder: extracting already adds one, and the game loads scripts at most one folder deep.
                download.write(str(file_path), arcname=file_path.name)


def main(project_root: Optional[Path] = None) -> None:
    """Build the mod in project_root, by default this script's folder."""
    if project_root is None:
        project_root = Path(__file__).resolve().parent
    else:
        project_root = Path(project_root)

    archive_path = project_root / "dist" / ARCHIVE_NAME
    package_path = project_root / "dist" / PACKAGE_NAME
    download_path = project_root / "dist" / DOWNLOAD_NAME
    for output_path in (archive_path, package_path, download_path):
        remove_output(output_path)
    check_python_version()

    build_dir = project_root / "build"
    clean_build(build_dir)
    compile_sources(project_root / "src", build_dir)
    verify_bytecode(build_dir)
    # Read and checked before writing anything, so a mistake in the package sources or a missing document leaves no file.
    resources = menu_package.build_menu_resources(project_root / "package")
    document_paths = [project_root / name for name in DOCUMENT_NAMES]
    check_documents(document_paths)
    create_archive(build_dir, archive_path)
    create_package(resources, package_path)
    create_download([archive_path, package_path] + document_paths, download_path)
    print("Built dist/{}, dist/{} and dist/{}.".format(ARCHIVE_NAME, PACKAGE_NAME, DOWNLOAD_NAME))


if __name__ == "__main__":
    main()
