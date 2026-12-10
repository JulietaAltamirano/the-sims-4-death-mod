import os
import py_compile
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path


ARCHIVE_NAME = "DeathMenu.ts4script"
# Fixed to what the game loads (docs/internals.md), not taken from the interpreter running the build.
GAME_BYTECODE_MAGIC = bytes.fromhex("420d0d0a")


def checkPythonVersion():
    if sys.version_info[:2] != (3, 7):
        raise SystemExit(
            "Python 3.7.x is required to build the mod; running {}.{}.{}.".format(
                sys.version_info[0], sys.version_info[1], sys.version_info[2]
            )
        )


def removeArchive(archivePath):
    try:
        archivePath.unlink()
    except FileNotFoundError:
        pass


def cleanBuild(buildDir):
    if buildDir.exists():
        shutil.rmtree(str(buildDir))


def compileSources(sourceDir, buildDir):
    sourceFiles = sorted(sourceDir.rglob("*.py"))
    if not sourceFiles:
        raise RuntimeError("No Python source files found under {}.".format(sourceDir))

    for sourceFile in sourceFiles:
        relativePath = sourceFile.relative_to(sourceDir)
        bytecodePath = (buildDir / relativePath).with_suffix(".pyc")
        bytecodePath.parent.mkdir(parents=True, exist_ok=True)
        py_compile.compile(
            str(sourceFile),
            cfile=str(bytecodePath),
            dfile=relativePath.as_posix(),
            doraise=True,
        )


def verifyBytecode(buildDir):
    bytecodeFiles = sorted(buildDir.rglob("*.pyc"))
    if not bytecodeFiles:
        raise RuntimeError("No compiled Python bytecode found under {}.".format(buildDir))

    for bytecodeFile in bytecodeFiles:
        with bytecodeFile.open("rb") as compiledFile:
            actualMagic = compiledFile.read(len(GAME_BYTECODE_MAGIC))
        if actualMagic != GAME_BYTECODE_MAGIC:
            raise RuntimeError("Invalid Python bytecode magic number in {}.".format(bytecodeFile))


def createArchive(buildDir, archivePath):
    bytecodeFiles = sorted(buildDir.rglob("*.pyc"))
    archivePath.parent.mkdir(parents=True, exist_ok=True)
    temporaryFile = tempfile.NamedTemporaryFile(
        prefix="{}.".format(archivePath.name),
        suffix=".tmp",
        dir=str(archivePath.parent),
        delete=False,
    )
    temporaryPath = Path(temporaryFile.name)
    temporaryFile.close()

    try:
        with zipfile.ZipFile(
            str(temporaryPath), "w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for bytecodeFile in bytecodeFiles:
                archive.write(
                    str(bytecodeFile),
                    arcname=bytecodeFile.relative_to(buildDir).as_posix(),
                )
        os.replace(str(temporaryPath), str(archivePath))
    finally:
        if temporaryPath.exists():
            temporaryPath.unlink()


def main(projectRoot=None):
    if projectRoot is None:
        projectRoot = Path(__file__).resolve().parent
    else:
        projectRoot = Path(projectRoot)

    archivePath = projectRoot / "dist" / ARCHIVE_NAME
    removeArchive(archivePath)
    checkPythonVersion()

    buildDir = projectRoot / "build"
    cleanBuild(buildDir)
    compileSources(projectRoot / "src", buildDir)
    verifyBytecode(buildDir)
    createArchive(buildDir, archivePath)
    print("Built dist/{}.".format(ARCHIVE_NAME))


if __name__ == "__main__":
    main()
