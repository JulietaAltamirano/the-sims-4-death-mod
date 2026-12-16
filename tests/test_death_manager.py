from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from death_menu import death_manager


def test_living_sim_is_not_rejected() -> None:
    """When the Sim is alive, not a ghost and not dying, no rejection reason is returned."""
    assert death_manager.rejection_reason(is_dead=False, is_ghost=False, is_dying=False) is None


@pytest.mark.parametrize(
    "is_dead, is_ghost, is_dying",
    [
        (True, False, False),
        (False, True, False),
        (False, False, True),
        (True, True, True),
    ],
    ids=["dead", "ghost", "dying", "every_state"],
)
def test_sim_that_cannot_die_is_rejected(is_dead: bool, is_ghost: bool, is_dying: bool) -> None:
    """When the Sim is dead, a ghost, dying, or all of them, a non-empty rejection reason is returned."""
    assert death_manager.rejection_reason(is_dead=is_dead, is_ghost=is_ghost, is_dying=is_dying)


@pytest.mark.parametrize(
    "death_interaction, expected",
    [(SimpleNamespace(), True), (None, False)],
    ids=["with_death_interaction", "without_death_interaction"],
)
def test_dying_state_follows_the_game_death_marker(
    monkeypatch: pytest.MonkeyPatch, death_interaction: object, expected: bool
) -> None:
    """When the game reports a death interaction for the Sim, it is dying; when it reports none, it is not."""
    sim = SimpleNamespace()
    get_death_interaction = Mock(return_value=death_interaction)
    monkeypatch.setattr(death_manager, "get_death_interaction", get_death_interaction)

    assert death_manager.is_dying(sim) is expected
    get_death_interaction.assert_called_once_with(sim)
