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

## Contents

- [Game files](internals/game-files.md): Script archives, decompiled code, the combined tuning and the package format.
- [Script mods](internals/script-mods.md): Console commands, how script mods load, and the tuning and instance managers.
- [Pie menu](internals/pie-menu.md): The pie menu, its categories and its strings.
- [Sim ages and tuning tests](internals/tuning-tests.md): The `Age` enum and how tuning tests behave.
- [Sim and object state](internals/sim-and-objects.md): Objects on the lot, where a Sim is, its posture, buffs and statistics.
- [Deaths](internals/deaths.md): How death interactions work and the deaths of the base game.
- [Pack deaths](internals/pack-deaths.md): The deaths each pack adds, their tests and what causes them.
- [Death exceptions](internals/death-exceptions.md): Which Sims cannot die, what occults are refused and what saves a Sim.
- [Packs](internals/packs.md): How to tell which packs are available, and which packs deaths need.
