# Pie menu

Verified facts about the game's internal code. See [the index](../internals.md).

## Pie menu and strings

Confirmed in-game on 2026-12-14 in build `1.130.84.1020`.

- The pie menu adds "..." after a category name, so the name must not include it.
- A string with no entry in the table of the game's language shows blank: with the game in `es_ES`, an English table is not used
  as a fallback.

## Pie menu categories

Confirmed in-game on 2026-12-15 in build `1.130.84.1020`, in the menu opened with Shift+Click.

- A category with a `_parent` shows as a submenu inside its parent. Three levels (category, subcategory, option) render.
- A category with no menu item is not shown.
- Options of one category show in alphabetical order of their names, clockwise from the top, not in the order that
  `potential_interactions` yields them. Confirmed on 2026-12-25 in build `1.130.87.1020`, with the game in English.
- With `_collapsible = False`, a category that holds a single option still shows as a submenu.
- A higher `_display_priority` is shown first, clockwise from the top of the pie menu.
- `get_pie_menu_category` must return the loaded category tuning, not its id.
- Read from the code: one interaction class can offer several menu items. `potential_interactions` yields one `AffordanceObjectPair`
  per item, and its extra arguments reach `__init__`, `_get_name` and `get_pie_menu_category`
  (`simulation/interactions/base/cheat_interaction.py`).
- Read from the code of build `1.130.87.1020`: each time a pie menu is built, the game calls `potential_interactions(context)` on
  the target, which calls each affordance's `potential_interactions(target, context, ...)`
  (`simulation/server_commands/interaction_commands.py`, `simulation/objects/script_object.py`). Items are therefore computed
  again every time the menu opens, from the target's current state.
