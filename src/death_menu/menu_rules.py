"""Decide when the "Death..." menu is offered, without importing the game."""


def is_menu_visible(*, is_own_sim: bool, is_from_pie_menu: bool, is_dead: bool, is_ghost: bool) -> bool:
    """Return whether the menu is offered for the targeted Sim."""
    # A request that does not come from the pie menu was not made by the player, for example autonomy.
    if not is_own_sim or not is_from_pie_menu:
        return False
    # A playable ghost does not count as dead for the game, so both states are needed.
    return not is_dead and not is_ghost
