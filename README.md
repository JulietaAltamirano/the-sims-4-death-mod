# Death Menu

A mod for The Sims 4 that adds a "Death..." menu to Sims, to choose how they die.
It is in early development: it offers some of the base game deaths.

It works with the base game alone and with any expansion, game and stuff packs. A death that needs packs is offered only when all of
them are available, and adding, removing or turning off a pack is picked up when the game restarts, with nothing to configure.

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

The menu needs both files. If `DeathMenu.package` is missing, the log says so.
Its texts are in English only for now, so with the game in another language the entries show without a name.

## Deaths

| Category | Death | Ages |
| --- | --- | --- |
| Accidents | Fire | Child to elder |
| Accidents | Electrocution | Teen to elder |
| Accidents | Drowning | Child to elder |
| Accidents | Meteorite | Teen to elder |
| Emotional | Laughter | Young adult to elder |
| Emotional | Anger | Young adult to elder |
| Emotional | Embarrassment | Young adult to elder |
| Natural | Hunger | Teen to elder |
| Natural | Old age | Elder |
| Natural | Elder exhaustion | Elder |

Picking a death kills the Sim without asking for confirmation. Save before using it if you want to keep the Sim.

Some deaths are shown disabled, with a tooltip saying what is missing, until the Sim is where the game can run them:
drowning needs the Sim to be swimming in a pool, and meteorite needs the Sim to be outdoors.

The menu only offers the deaths the Sim's age allows, as the game's own tuning for each death sets them. Old age and elder
exhaustion are the exception: the tuning allows them from teen on, but the mod offers them to elders only. Babies, infants and
toddlers do not see **Death...** at all.

A Sim whose pregnancy is showing does not see **Death...** either, because the game refuses these deaths from the first trimester
on. Before the pregnancy shows, the menu works as usual.

The cowplant death is not included. The game only runs it with a hungry cowplant as the target and on a Sim drained by it, and the
menu cannot provide either one.

## Version and log

Open the in-game console and run `deathmenu.version` to display the installed mod version.
The mod writes `DeathMenu.log` beside `DeathMenu.ts4script`, even when the archive is one folder deep.
If that folder cannot be written, it falls back to the user's home folder. The log starts fresh on each game launch.
