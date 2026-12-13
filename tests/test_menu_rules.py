import pytest

from death_menu import menu_rules


def test_menu_is_visible_for_the_living_controlled_sim() -> None:
    assert menu_rules.is_menu_visible(is_own_sim=True, is_from_pie_menu=True, is_dead=False, is_ghost=False)


@pytest.mark.parametrize(
    "is_own_sim, is_from_pie_menu, is_dead, is_ghost",
    [
        (False, True, False, False),
        (True, False, False, False),
        (True, True, True, False),
        (True, True, False, True),
    ],
    ids=["another_sim", "not_from_pie_menu", "dead", "ghost"],
)
def test_menu_is_hidden(is_own_sim: bool, is_from_pie_menu: bool, is_dead: bool, is_ghost: bool) -> None:
    assert not menu_rules.is_menu_visible(
        is_own_sim=is_own_sim, is_from_pie_menu=is_from_pie_menu, is_dead=is_dead, is_ghost=is_ghost
    )
