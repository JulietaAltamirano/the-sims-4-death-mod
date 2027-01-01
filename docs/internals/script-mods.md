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

## Interaction context

Read on 2027-01-01 from the code of build `1.130.87.1020`, with the same bytecode in build `1.130.60.1030`.

- `InteractionContext(sim, source, priority)` takes those three arguments first. `context.sim` is the Sim that acts, and
  `context.source` is what asked for the interaction, such as `InteractionContext.SOURCE_PIE_MENU`, `SOURCE_AUTONOMY` or
  `SOURCE_SCRIPT` (`simulation/interactions/context.py`).
- `Priority` has its levels in `simulation/interactions/priority.py`.

## Script mod loading

The first three points were confirmed in-game on 2026-12-12 in build `1.130.84.1020`. The rest come from
`core/sims4/importer/utils.py`, which has the same code in builds `1.130.60.1030` and `1.130.84.1020`.

- Script archives (`.ts4script`) load from the `Mods` folder and from a folder one level below it.
- The game imports every `.pyc` in an archive, including modules that nothing else imports.
- A module's `__file__` contains the path of its archive, followed by the module's path inside it.
- The module name comes from the path inside the archive: `package/module.pyc` is `package.module`, and `__init__.pyc` is the package.
- Modules are imported with `builtins.__import__`, so a module that is already loaded is not executed again.
- An exception raised during an import is caught and sent to the game's logger, and the remaining modules are still imported.

## Loading tuning from a script

Read on 2027-01-01 from the code of build `1.130.87.1020`. Every file cited has the same bytecode in build `1.130.60.1030`.

- `services.get_instance_manager(resource_type)` returns the instance manager of a tuning type. It is the item access of the
  game's `InstanceTuningManagers` (`simulation/services/__init__.py`).
- `manager.add_on_load_complete(callback)` calls `callback(manager)` once the manager has loaded all its tuning, or at once when
  it already has. `manager.TYPE` is its resource type (`core/sims4/tuning/instance_manager.py`).
- `sims4.resources.get_resource_key(instance_id, resource_type)` returns `Key(resource_type, instance_id)` for an integer. For
  text that is not a number, it hashes the name of the file (`core/sims4/resources.py`).
- The super affordances of an object tuning are its `_super_affordances` list, which `ScriptObject.super_affordances` reads
  every time it is called (`simulation/objects/script_object.py`).

## Tuning and instance managers

Confirmed in-game on 2026-12-13 and 2026-12-14 in build `1.130.84.1020`, except where a point says it was read from the code.

- Human Sims use the object tuning `object_sim` (instance `14965`). Appending an interaction to its `_super_affordances` once the
  `OBJECT` and `INTERACTION` instance managers have loaded adds it to their menu.
- Loaded tuning is in `manager.types`, keyed by `sims4.resources.get_resource_key(instance_id, resource_type)`. The `get` method
  of the `OBJECT` manager looks up catalog object definitions instead, and raises `TypeError` for `object_sim`.
- Read from the code: load-complete callbacks run again when a pack is hot-loaded (`core/sims4/tuning/instance_manager.py`,
  `simulation/services/tuning_managers.py`).
- Read from the code: the game replaces the standard `enum` module with its own (`core/enum.py`).
