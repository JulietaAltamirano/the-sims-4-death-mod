import pytest

from death_menu import menu_rules


def test_menu_is_visible_for_the_living_controlled_sim() -> None:
    """When a living Sim targets itself from the pie menu, the menu is visible."""
    assert menu_rules.is_menu_visible(
        is_own_sim=True, is_from_pie_menu=True, is_dead=False, is_ghost=False, is_dying=False,
        is_death_disabled=False, has_no_deaths_buff=False,
    )


@pytest.mark.parametrize(
    "is_own_sim, is_from_pie_menu, is_dead, is_ghost, is_dying, is_death_disabled, has_no_deaths_buff",
    [
        (False, True, False, False, False, False, False),
        (True, False, False, False, False, False, False),
        (True, True, True, False, False, False, False),
        (True, True, False, True, False, False, False),
        (True, True, False, False, True, False, False),
        (True, True, False, False, False, True, False),
        (True, True, False, False, False, False, True),
    ],
    ids=["another_sim", "not_from_pie_menu", "dead", "ghost", "dying", "death_disabled", "no_deaths_buff"],
)
def test_menu_is_hidden(
    is_own_sim: bool,
    is_from_pie_menu: bool,
    is_dead: bool,
    is_ghost: bool,
    is_dying: bool,
    is_death_disabled: bool,
    has_no_deaths_buff: bool,
) -> None:
    """When the target is another Sim, the source is not the pie menu, or the Sim is dead, a ghost, dying or cannot die, it is hidden."""
    assert not menu_rules.is_menu_visible(
        is_own_sim=is_own_sim,
        is_from_pie_menu=is_from_pie_menu,
        is_dead=is_dead,
        is_ghost=is_ghost,
        is_dying=is_dying,
        is_death_disabled=is_death_disabled,
        has_no_deaths_buff=has_no_deaths_buff,
    )
