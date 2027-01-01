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
- Subcategories with the same `_display_priority` show in alphabetical order of their names. Confirmed on 2026-12-26 in build
  `1.130.87.1020`, with the game in English.
- `get_pie_menu_category` must return the loaded category tuning, not its id.
- Read from the code: one interaction class can offer several menu items. `potential_interactions` yields one `AffordanceObjectPair`
  per item, and its extra arguments reach `__init__`, `_get_name` and `get_pie_menu_category`
  (`simulation/interactions/base/cheat_interaction.py`).
- Read from the code of build `1.130.87.1020`: each time a pie menu is built, the game calls `potential_interactions(context)` on
  the target, which calls each affordance's `potential_interactions(target, context, ...)`
  (`simulation/server_commands/interaction_commands.py`, `simulation/objects/script_object.py`). Items are therefore computed
  again every time the menu opens, from the target's current state.

## Interaction class methods

Read on 2027-01-01 from the bytecode of build `1.130.87.1020`. Every file cited has the same bytecode in build `1.130.60.1030`.

- `ImmediateSuperInteraction` (`simulation/interactions/base/immediate_interaction.py`) is a `SuperInteraction` whose `immediate`
  property is `True`.
- `SuperInteraction.potential_interactions(cls, target, context, **kwargs)` is a generator. Unless the interaction is only
  available as a rally, it yields the `AffordanceObjectPair` of `cls.generate_aop(target, context, **kwargs)`, after any rally
  items (`simulation/interactions/base/super_interaction.py`).
- `Interaction.get_name`, `_get_name`, `get_pie_menu_category`, `get_display_tooltip` and `create_localized_string` are
  flexmethods (`simulation/interactions/base/interaction.py`). A `sims4.utils.flexmethod` receives the class and then the
  instance, which is `None` when it is called on the class (`core/sims4/utils.py`).
- `get_name` calls `_get_name(target=..., context=..., **interaction_parameters)` and then applies the name modifiers, such as
  the cost of the interaction. The base `_get_name` returns a localized string that `create_localized_string` built from
  `display_name`, so an override returns a localized string too.
- The base `get_pie_menu_category` returns the `category` tunable.
- The base `get_display_tooltip` returns the `display_tooltip` tunable as a localized string, or `None`.
- `singletons.DEFAULT` marks an argument that was not given, and it is falsy (`core/singletons.py`).
- `Interaction._test(cls, target, context, **interaction_parameters)` returns `TestResult.TRUE`, and `SuperInteraction._test`
  adds its own checks. An override that calls `super()._test` keeps them.
- `TestResult(False, reason, tooltip=...)` is falsy and keeps the reason as `result.reason`
  (`simulation/event_testing/results.py`).
- `SuperInteraction._run_interaction_gen(self, timeline)` is a generator, so an override delegates to it with `yield from`.

## Localized strings

Read on 2027-01-01 from `core/sims4/localization/__init__.py` in build `1.130.87.1020`, with the same bytecode in `1.130.60.1030`.

- `sims4.localization._create_localized_string(string_id, *tokens)` returns the `LocalizedString` of a string table key.
- `TunableLocalizedStringFactory`, the type of the game's tuned texts, calls that function with the tuned key.

## Disabled menu items

Read on 2026-12-25 from the code of build `1.130.60.1030`. Each file cited has the same bytecode in build `1.130.87.1020`.

- A menu item whose test fails is added disabled when its `TestResult` has a `tooltip`, and left out when it has none
  (`ChoiceMenu.add_aop` and `is_valid_aop`, `simulation/interactions/choices.py`).
- The tooltip is a callable. The server passes it to `affordance.create_localized_string(tooltip, context=..., target=...,
  **interaction_parameters)`, which calls it with the interaction's tokens, and sends the result as the item's `disabled_text`
  (`simulation/server_commands/interaction_commands.py`, `simulation/objects/base_interactions.py`).
- The parameters of an `AffordanceObjectPair` reach the test of its item: `AffordanceObjectPair.test` passes them to
  `affordance.test`, and `Interaction.test` passes them on to `_test`. So each item of one interaction class can fail on its own.
  Read from the bytecode (`simulation/interactions/aop.pyc`, `simulation/interactions/base/interaction.pyc`).

Confirmed in-game on 2026-12-25 in build `1.130.87.1020`, in the menu opened with Shift+Click:

- An item that fails with a tooltip shows disabled, with that text as its tooltip, while the other items of the same interaction
  class stay enabled.
- A Sim swimming in a pool can be Shift+Clicked and shows its pie menu.
- A category whose only item is disabled shows disabled itself. Confirmed on 2026-12-27 in build `1.130.87.1020`.
- An interaction added by a script mod to Sims is not offered on a sleeping Sim. Confirmed on 2026-12-27 in build `1.130.87.1020`;
  see [Suppressed interactions](#suppressed-interactions) for the cause.

## Suppressed interactions

Read on 2026-12-28 from the code of build `1.130.60.1030` and the combined tuning of build `1.130.87.1020`.

- A buff can suppress interactions through the `provided_affordance_compatibility` of its autonomy modifier
  (`AutonomyModifier.affordance_suppressed`, `simulation/autonomy/autonomy_modifier.py`, read from the bytecode).
- `buff_Sim_IsSleeping` (`10094`) has one that excludes every interaction but a short list, such as `sim_WakeUp` (`10219`).
- An interaction that matches `AutonomyModifier.ALWAYS_WHITELISTED_AFFORDANCES`, tuned in the module tuning `autonomy.autonomy_modifier`,
  is never suppressed. Whether a script can add to it was not checked in-game.

Confirmed in-game on 2026-12-28 in build `1.130.87.1020`, with an interaction added by a script mod to Sims: the item is created and its
test passes on a sleeping Sim, and `sim.check_affordance_for_suppression` returns `True` for it. It returns `False` while the Sim is
awake, also lying in bed. Which modifier suppresses it was not isolated.

## Tooltips of enabled items

Read on 2026-12-28 from the code of build `1.130.60.1030`.

- For an item whose test passes, the server calls `affordance.get_display_tooltip(override=..., context=..., target=...,
  **interaction_parameters)` and, when it returns a value, sends it as the item's `success_tooltip`
  (`simulation/server_commands/interaction_commands.py`).

Confirmed in-game on 2026-12-28 in build `1.130.87.1020`, in the menu opened with Shift+Click:

- An enabled item with a `success_tooltip` shows that text as its tooltip.
