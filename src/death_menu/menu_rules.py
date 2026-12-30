"""Decide when the "Death..." menu is offered."""

from death_menu import death_manager


def is_menu_visible(
    *,
    is_own_sim: bool,
    is_from_pie_menu: bool,
    is_dead: bool,
    is_ghost: bool,
    is_dying: bool,
    is_death_disabled: bool,
    has_no_deaths_buff: bool
) -> bool:
    """Return whether the menu is offered for the targeted Sim."""
    # A request that does not come from the pie menu was not made by the player, for example autonomy.
    if not is_own_sim or not is_from_pie_menu:
        return False
    # The same rule that guards the death itself, so the menu and the execution cannot disagree.
    reason = death_manager.rejection_reason(
        is_dead=is_dead,
        is_ghost=is_ghost,
        is_dying=is_dying,
        is_death_disabled=is_death_disabled,
        has_no_deaths_buff=has_no_deaths_buff,
    )
    return reason is None
