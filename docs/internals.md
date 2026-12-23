# Game internals

Verified facts about the game's internal code. Each entry states the build where it was verified.

## Verified build

Verified on 2026-12-04.

| Item | Value | Source |
| --- | --- | --- |
| Game build | `1.130.60.1030` | `GameVersion.txt` in the user data folder (`Documents/Electronic Arts/<game folder>/`) |
| Python version | 3.7.0 | File and product version of `Game/Bin/python37_x64.dll` |
| Bytecode magic number | `42 0D 0D 0A` (3394, Python 3.7) | First four bytes of all 3,266 `.pyc` files in the script archives |

The user data folder name is localized (for example, `Los Sims 4` on a Spanish installation).

## Script archives

Located in `Data/Simulation/Gameplay/` inside the game installation.

| Archive | `.pyc` files |
| --- | --- |
| `base.zip` | 420 |
| `core.zip` | 121 |
| `simulation.zip` | 2,725 |

File paths quoted in this document are relative to the archive root and prefixed with the archive name, for example
`simulation/interactions/utils/death.py`.

## Decompiled code

The decompiled code is EA's property: keep it outside this repository and do not commit it.

- Of the 3,266 files, 3,054 produce syntactically valid Python 3.7. The other 212 are partial and have a `.pyasm` disassembly next to them.
- Valid syntax does not prove that the output matches the original logic. Check a method against its bytecode before relying on it.

## Console commands

Read on 2026-12-11 from the bytecode of `core/sims4/commands.py` in build `1.130.60.1030`; the file decompiles only partially.
Its code is the same in build `1.130.84.1020`.

- `sims4.commands.Command(name, command_type=...)` returns the decorator that registers a function as a console command.
- The game passes the session ID only to parameters named `_connection` or `_account`, as keyword arguments.
- Arguments typed in the console are matched to the function's parameters in order and converted according to their type annotations.
- `sims4.commands.CheatOutput(_connection)` creates a callable that prints a line to the cheat console of that session.
- If a command raises an exception, the console shows `Error: <exception>`.
- A `CommandType.Live` command runs from the cheat console with `testingcheats` off or on (in-game, 2026-12-12, build `1.130.84.1020`).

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

## Combined tuning

Read on 2026-12-17 from the files of build `1.130.87.1020`.

- The game ships its tuning as a combined tuning resource, type `0x62E94D38`.
- In `Data/Simulation/SimulationFullBuild0.package` it is plain XML. In `Data/Simulation/SimulationDeltaBuild0.package` it is a
  binary `PackedXmlDocument` (DATA format), and that is the one that applies.
- Both give the same values for the tuning compared: the age test of `death_Fire`.

## Package files

Checked on 2026-12-14 against the files of build `1.130.84.1020`. A `.package` uses the DBPF 2.1 format, and the game loads
resources compressed with zlib.

| Resource | Type | Group in a mod package | Instance |
| --- | --- | --- | --- |
| Interaction tuning | `0xE882D22F` | `0` | Tuning id |
| Pie menu category tuning | `0x03E9D964` | `0` | Tuning id |
| Pie menu category SimData | `0x545AC67A` | `0x00E9D967` | Id of its category tuning |
| String table (STBL version 5) | `0x220557DA` | `0x80000000` | Language in the top byte |

- The language byte of Spanish (Spain) is `0x13`. English is `0x00` by modding convention; it was not tried with the game in English.
- The game's own string tables use group `0`.
- Category names, parents and order are exported to the client (`ExportModes.All` in
  `simulation/interactions/pie_menu_category.py`), so a category needs a SimData next to its tuning.
- SimData column hashes are the FNV-1 32-bit hash of the column name in lowercase.
- The SimData and string table layouts were checked by rebuilding, byte for byte, a Spanish string table of the game and the 274
  pie menu categories that have no icons or other extras.

## Pie menu and strings

Confirmed in-game on 2026-12-14 in build `1.130.84.1020`.

- The pie menu adds "..." after a category name, so the name must not include it.
- A string with no entry in the table of the game's language shows blank: with the game in `es_ES`, an English table is not used
  as a fallback.

## Pie menu categories

Confirmed in-game on 2026-12-15 in build `1.130.84.1020`, in the menu opened with Shift+Click.

- A category with a `_parent` shows as a submenu inside its parent. Three levels (category, subcategory, option) render.
- A category with no menu item is not shown.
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

## Sim ages

Read on 2026-12-17 from the code of build `1.130.87.1020`.

- `sim_info.age` returns a member of `Age` (`simulation/sims/sim_info_base_wrapper.py`).
- `Age` has `BABY = 1`, `TODDLER = 2`, `CHILD = 4`, `TEEN = 8`, `YOUNGADULT = 16`, `ADULT = 32`, `ELDER = 64` and
  `INFANT = 128` (`simulation/sims/sim_info_types.py`).
- Every member has a `name`, the text of its member name (`EnumBase.name`, `core/enum.py`).

## Death interactions

Read on 2026-12-16 from the code of build `1.130.60.1030`:

- The game's `DebugDeathInteraction` gives a death from a pie menu option: it creates
  `InteractionContext(sim, InteractionContext.SOURCE_PIE_MENU, Priority.Critical)` and calls
  `sim.push_super_affordance(death_interaction, None, context)`. A failed push is falsy, and `result.test_result.reason` carries
  the reason when the test refused it (`simulation/interactions/utils/death_interactions.py`).
- `DeathSuperInteraction.__init__` sets the priority to `Priority.Critical`, whatever the context asks for.
- A Sim is dying while `get_death_interaction(sim)` (`simulation/interactions/utils/death.py`) is not `None`.
- `DeathSuperInteraction` sets that marker on the Sim in `on_added_to_queue`, which `InteractionQueue.append` calls, and removes it in
  `_exited_pipeline` (`simulation/interactions/utils/death_interactions.py`, `simulation/interactions/interaction_queue.py`). A Sim
  therefore counts as dying as soon as the death is queued.
- Saving is locked while a death is queued or running: `on_added_to_queue` calls `lock_save` of the persistence service, and
  `_exited_pipeline` calls `unlock_save` however the interaction ends.
- `DeathSuperInteraction.test` fails when the Sim already has another death interaction. For an interaction with `death_info`, it also
  fails when death is disabled globally or a trait forbids the Sim to die. The decompiled source nests these checks wrongly; their
  order was read from the bytecode.
- `sim_info.is_dead` is true when the Sim cannot be instantiated, or its death type is set and is not `NONE`
  (`simulation/sims/sim_info.py`). `sim_info.is_ghost` reads the ghost traits instead (`simulation/interactions/utils/death.py`).

Confirmed in-game on 2026-12-17 in build `1.130.87.1020`:

- `death_Fire` (`77372`), pushed that way on a Sim that is not burning, runs the whole death: the Sim coughs and dies with no
  flames, the Grim Reaper arrives, the game asks whether to keep the Sim as a playable ghost, and an urnstone is created.
- The family tree shows the death by fire at once. After saving and reloading, it still does, and the urnstone and the ghost
  trait are kept.
- The push also succeeds on a child, who dies. Whether the game ever kills a child by fire on its own was not checked.
- With death disabled (`death.toggle`), the push fails and `result.test_result.reason` is `Death is disabled.`

Read on 2026-12-17 from the combined tuning of build `1.130.87.1020`:

- `death_Fire` (`77372`) has a `sim_info` test in its `test_globals`, on `Actor`, that allows `CHILD`, `TEEN`, `YOUNGADULT`,
  `ADULT` and `ELDER`. `BABY`, `INFANT` and `TODDLER` cannot die by fire.
- Its other global tests do not involve age: `testSet_SelfOrNone` (`39374`), a buff blacklist, `testSet_PregnantDisallow`
  (`25731`), and two pack test sets that each blacklist one trait, `testSet_NoRobots` (`228130`) and
  `testSetInstance_EP20_IF_Disallow` (`464033`).
