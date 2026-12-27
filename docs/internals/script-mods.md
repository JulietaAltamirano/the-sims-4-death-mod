# Script mods

Verified facts about the game's internal code. See [the index](../internals.md).

## Console commands

Read on 2026-12-11 from the bytecode of `core/sims4/commands.py` in build `1.130.60.1030`; the file decompiles only partially.
Its code is the same in build `1.130.84.1020`.

- `sims4.commands.Command(name, command_type=...)` returns the decorator that registers a function as a console command.
- The game passes the session ID only to parameters named `_connection` or `_account`, as keyword arguments.
- Arguments typed in the console are matched to the function's parameters in order and converted according to their type annotations.
- `sims4.commands.CheatOutput(_connection)` creates a callable that prints a line to the cheat console of that session.
- If a command raises an exception, the console shows `Error: <exception>`.
- A `CommandType.Live` command runs from the cheat console with `testingcheats` off or on (in-game, 2026-12-12, build `1.130.84.1020`).
- `sims.add_buff` is registered as `CommandType.Automation` and does not run from the cheat console. `loot.apply_to_sim` is
  registered as `CommandType.DebugOnly` (`simulation/server_commands/sim_commands.py`, `loot_commands.py`; read from the code of build
  `1.130.60.1030`, the first one also tried in-game on 2026-12-27 in build `1.130.87.1020`).

## Script mod loading

The first three points were confirmed in-game on 2026-12-12 in build `1.130.84.1020`. The rest come from
`core/sims4/importer/utils.py`, which has the same code in builds `1.130.60.1030` and `1.130.84.1020`.

- Script archives (`.ts4script`) load from the `Mods` folder and from a folder one level below it.
- The game imports every `.pyc` in an archive, including modules that nothing else imports.
- A module's `__file__` contains the path of its archive, followed by the module's path inside it.
- The module name comes from the path inside the archive: `package/module.pyc` is `package.module`, and `__init__.pyc` is the package.
- Modules are imported with `builtins.__import__`, so a module that is already loaded is not executed again.
- An exception raised during an import is caught and sent to the game's logger, and the remaining modules are still imported.

## Tuning and instance managers

Confirmed in-game on 2026-12-13 and 2026-12-14 in build `1.130.84.1020`, except where a point says it was read from the code.

- Human Sims use the object tuning `object_sim` (instance `14965`). Appending an interaction to its `_super_affordances` once the
  `OBJECT` and `INTERACTION` instance managers have loaded adds it to their menu.
- Loaded tuning is in `manager.types`, keyed by `sims4.resources.get_resource_key(instance_id, resource_type)`. The `get` method
  of the `OBJECT` manager looks up catalog object definitions instead, and raises `TypeError` for `object_sim`.
- Read from the code: load-complete callbacks run again when a pack is hot-loaded (`core/sims4/tuning/instance_manager.py`,
  `simulation/services/tuning_managers.py`).
- Read from the code: the game replaces the standard `enum` module with its own (`core/enum.py`).
