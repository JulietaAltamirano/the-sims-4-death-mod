# Death Menu

A mod for The Sims 4 that adds a "Death..." menu to Sims, to choose how they die.
It is in early development: **Accidents > Fire** is the only death so far.

## Build

Building requires Python 3.7.x because the game cannot load bytecode compiled with other versions.

Run this command from the repository root to create `dist/DeathMenu.ts4script` and `dist/DeathMenu.package`:

```
python build.py
```

## Install

1. Copy `DeathMenu.ts4script` and `DeathMenu.package` to `Documents/Electronic Arts/The Sims 4/Mods`, either directly or one
   folder deep.
2. In the game, open **Game Options > Other** and enable **Enable Custom Content and Mods** and **Script Mods Allowed**.
3. Restart the game.

## Open the menu

1. Open the cheat console (Ctrl+Shift+C) and run `testingcheats true`.
2. Shift+Click the living Sim you are controlling and choose **Death...**, then a category and an option.

The categories are Accidents, Emotional, Natural, Supernatural and Pack-specific. A category with no options is not shown.

The menu only offers the deaths the Sim's age allows, as the game's own tuning for each death sets them. Fire is offered to
children, teens, young adults, adults and elders, so babies, infants and toddlers do not see **Death...** at all.

**Accidents > Fire** kills the Sim without asking for confirmation. Save before using it if you want to keep the Sim.

The menu needs both files. If `DeathMenu.package` is missing, the log says so.
Its texts are in English only for now, so with the game in another language the entries show without a name.

## Version and log

Open the in-game console and run `deathmenu.version` to display the installed mod version.
The mod writes `DeathMenu.log` beside `DeathMenu.ts4script`, even when the archive is one folder deep.
If that folder cannot be written, it falls back to the user's home folder. The log starts fresh on each game launch.
