from types import SimpleNamespace

import pytest

from death_menu import tuning_lookup


@pytest.mark.parametrize("tuning_id, expected", [(1, "tuning"), (2, None)], ids=["loaded", "not_loaded"])
def test_loaded_tuning_is_read_from_the_manager(monkeypatch: pytest.MonkeyPatch, tuning_id: int, expected: str) -> None:
    """When the manager holds the id, its tuning is returned; when it does not, None is returned."""
    manager = SimpleNamespace(types={("trait", 1): "tuning"})
    monkeypatch.setattr(tuning_lookup.services, "get_instance_manager", lambda _: manager)
    monkeypatch.setattr(tuning_lookup.sims4.resources, "get_resource_key", lambda instance_id, kind: (kind, instance_id))

    assert tuning_lookup.loaded_tuning("trait", tuning_id) == expected
