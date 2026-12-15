import pytest
import sims4.localization

from death_menu import localization


def test_string_is_created_from_its_table_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """When a localized string is requested for a key, it is the string the game creates for that key."""
    created = []
    monkeypatch.setattr(sims4.localization, "_create_localized_string", lambda key: created.append(key) or "localized")

    assert localization.localized_string(0x188931FD) == "localized"
    assert created == [0x188931FD]
