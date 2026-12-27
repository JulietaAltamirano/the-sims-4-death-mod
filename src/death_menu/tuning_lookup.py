"""Find the tuning the game has loaded."""

from typing import Any

import services
import sims4.resources


def loaded_tuning(manager_type: Any, tuning_id: int) -> Any:
    """Return the loaded tuning with the id, or None when the game has not loaded it."""
    tuning_key = sims4.resources.get_resource_key(tuning_id, manager_type)
    return services.get_instance_manager(manager_type).types.get(tuning_key)
