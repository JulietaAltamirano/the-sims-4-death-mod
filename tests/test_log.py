from pathlib import Path
from typing import Any, IO, List

import pytest

from death_menu import log


@pytest.fixture(autouse=True)
def reset_log_state(monkeypatch: pytest.MonkeyPatch) -> None:
    """Start each test as a new game launch."""
    monkeypatch.setattr(log, "_active_log_path", None)
    monkeypatch.setattr(log, "_log_started", False)


def test_log_is_written_beside_archive_at_mods_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the archive is in Mods, the message is written to a log beside it."""
    archive_path = tmp_path / "Mods" / "DeathMenu.ts4script"
    archive_path.parent.mkdir(parents=True)
    monkeypatch.setattr(log, "__file__", str(archive_path / "death_menu" / "log.py"))

    log.log("DeathMenu 0.1.0")

    assert (tmp_path / "Mods" / "DeathMenu.log").read_text(encoding="utf-8") == "DeathMenu 0.1.0\n"


def test_log_is_written_beside_archive_in_subfolder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the archive is one folder deep, the log is written in that folder."""
    archive_path = tmp_path / "Mods" / "DeathMenu" / "DeathMenu.ts4script"
    archive_path.parent.mkdir(parents=True)
    monkeypatch.setattr(log, "__file__", str(archive_path / "death_menu" / "log.py"))

    log.log("loaded")

    assert (tmp_path / "Mods" / "DeathMenu" / "DeathMenu.log").read_text(encoding="utf-8") == "loaded\n"


def test_log_uses_home_folder_without_archive(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the mod does not run from an archive, the log is written to the home folder."""
    home_path = tmp_path / "home"
    home_path.mkdir()
    monkeypatch.setattr(log, "__file__", str(tmp_path / "src" / "death_menu" / "log.py"))
    monkeypatch.setattr(Path, "home", lambda: home_path)

    log.log("outside archive")

    assert (home_path / "DeathMenu.log").read_text(encoding="utf-8") == "outside archive\n"


def test_new_log_session_truncates_previous_messages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When a log from a previous launch exists, the first message replaces it and later ones are appended."""
    archive_path = tmp_path / "Mods" / "DeathMenu.ts4script"
    monkeypatch.setattr(log, "__file__", str(archive_path / "death_menu" / "log.py"))
    log_path = tmp_path / "Mods" / "DeathMenu.log"
    log_path.parent.mkdir()
    log_path.write_text("previous launch\n", encoding="utf-8")

    log.log("current launch")
    log.log("command registered")

    assert log_path.read_text(encoding="utf-8") == "current launch\ncommand registered\n"


def test_log_falls_back_to_home_when_archive_folder_is_unwritable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the archive folder cannot be written, the message goes to the home folder."""
    archive_path = tmp_path / "Mods" / "DeathMenu.ts4script"
    home_path = tmp_path / "home"
    home_path.mkdir()
    archive_log_path = archive_path.parent / "DeathMenu.log"
    original_open = Path.open

    def open_log(path: Path, mode: str = "r", *args: Any, **kwargs: Any) -> IO[Any]:
        """Fail only for the log beside the archive."""
        if path == archive_log_path:
            raise OSError("not writable")
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(log, "__file__", str(archive_path / "death_menu" / "log.py"))
    monkeypatch.setattr(Path, "home", lambda: home_path)
    monkeypatch.setattr(Path, "open", open_log)

    log.log("fallback")

    assert (home_path / "DeathMenu.log").read_text(encoding="utf-8") == "fallback\n"


def test_log_does_not_raise_when_all_destinations_are_unwritable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When neither folder can be written, both are tried and no error is raised."""
    archive_path = tmp_path / "Mods" / "DeathMenu.ts4script"
    home_path = tmp_path / "home"
    attempted_paths: List[Path] = []

    def fail_open(path: Path, mode: str = "r", *args: Any, **kwargs: Any) -> IO[Any]:
        """Record the path and fail, as a read-only folder would."""
        attempted_paths.append(path)
        raise OSError("not writable")

    monkeypatch.setattr(log, "__file__", str(archive_path / "death_menu" / "log.py"))
    monkeypatch.setattr(Path, "home", lambda: home_path)
    monkeypatch.setattr(Path, "open", fail_open)

    log.log("cannot be saved")

    assert attempted_paths == [archive_path.parent / "DeathMenu.log", home_path / "DeathMenu.log"]


def test_log_does_not_raise_when_home_folder_cannot_be_found(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the home folder cannot be found, logging returns without raising."""
    def fail_home() -> Path:
        """Fail as Path.home does when there is no home folder."""
        raise KeyError("HOME")

    monkeypatch.setattr(log, "__file__", str(tmp_path / "src" / "death_menu" / "log.py"))
    monkeypatch.setattr(Path, "home", fail_home)

    log.log("cannot be saved")
