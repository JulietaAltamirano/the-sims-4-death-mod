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

