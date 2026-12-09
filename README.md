# Death Menu

A mod for The Sims 4 that will add a "Death..." menu to Sims, to choose how they die.
It is in early development and does not change anything in the game yet.

## Build

Building requires Python 3.7.x, because the game cannot load bytecode compiled with other versions.

The build script is not in the repository yet. Once it is added, this command will create `dist/DeathMenu.ts4script`:

```
python build.py
```

## Install

1. Copy `DeathMenu.ts4script` to `Documents/Electronic Arts/The Sims 4/Mods`, either directly or one folder deep.
2. In the game, open **Game Options > Other** and enable **Enable Custom Content and Mods** and **Script Mods Allowed**.
3. Restart the game.
