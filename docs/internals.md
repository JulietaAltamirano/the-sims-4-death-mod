# Game internals

Verified facts about the game's internal code. Each entry states the build where it was verified.

## Verified build

Verified on 2026-12-01.

| Item | Value | Source |
| --- | --- | --- |
| Game build | `1.129.39.1030` | `GameVersion.txt` in the user data folder (`Documents/Electronic Arts/<game folder>/`) |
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

- Of the 3,266 files, 3,051 produce syntactically valid Python 3.7. The other 215 are partial and have a `.pyasm` disassembly next to them.
- Valid syntax does not prove that the output matches the original logic. Check a method against its bytecode before relying on it.

