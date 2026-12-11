"""Write mod messages to a log file beside the script archive."""

from pathlib import Path
from typing import Optional


LOG_FILE_NAME = "DeathMenu.log"
_active_log_path: Optional[Path] = None
_log_started = False


def _get_log_path() -> Path:
    """Find the archive's folder, falling back to the user's home folder."""
    for parent in Path(__file__).parents:
        if parent.name.lower().endswith(".ts4script"):
            return parent.parent / LOG_FILE_NAME
    return Path.home() / LOG_FILE_NAME


def log(message: str) -> None:
    """Write a message without allowing logging failures to interrupt mod loading."""
    global _active_log_path, _log_started

    write_mode = "a" if _log_started else "w"
    try:
        if _active_log_path is None:
            _active_log_path = _get_log_path()
        with _active_log_path.open(write_mode, encoding="utf-8") as log_file:
            log_file.write("{}\n".format(message))
    except (OSError, RuntimeError):
        try:
            home_log_path = Path.home() / LOG_FILE_NAME
            if _active_log_path == home_log_path:
                return
            with home_log_path.open(write_mode, encoding="utf-8") as log_file:
                log_file.write("{}\n".format(message))
            _active_log_path = home_log_path
        except (OSError, RuntimeError):
            return

    _log_started = True
