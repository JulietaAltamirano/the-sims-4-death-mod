# Death Menu

A mod for The Sims 4 that adds a "Death..." menu to Sims, to choose how they die.
It offers deaths of the base game and of its packs; [Known limitations](#known-limitations) lists the ones it leaves out.

## Contents

- [Compatibility](#compatibility)
- [Languages](#languages)
- [Install](#install)
- [Open the menu](#open-the-menu)
- [Deaths](#deaths)
- [Known limitations](#known-limitations)
- [Version and log](#version-and-log)
- [Development](#development)
- [License](#license)

## Compatibility

Version 1.0.0 was tested with game build `1.130.87.1020`. A game update can break script mods, this one included.

The same download works with the base game alone and with any expansion, game and stuff packs. A death that needs packs is offered
only when all of them are available, and adding, removing or turning off a pack is picked up when the game restarts, with nothing to
configure.

## Languages

The menu's texts are in English and Spanish, following the language of the game, and in English with the game in any other language.
This document uses the English names.

## Install

The download is `DeathMenu.zip`, with `DeathMenu.ts4script`, `DeathMenu.package`, `LICENSE` and this document. Nothing else needs
to be installed.

1. Download `DeathMenu.zip` from the [latest release](https://github.com/JulietaAltamirano/the-sims-4-death-mod/releases/latest),
   not the "Source code" files that GitHub adds to every release, and extract it.
2. Copy `DeathMenu.ts4script` and `DeathMenu.package` to `Documents/Electronic Arts/The Sims 4/Mods`, either directly or one
   folder deep. The game translates the name of its folder in some languages: in Spanish it is `Los Sims 4`.
3. In the game, open **Game Options > Other** and enable **Enable Custom Content and Mods** and **Script Mods Allowed**.
4. Restart the game.

To update the mod, close the game and replace both files with the new ones. To uninstall it, close the game and delete both files,
and `DeathMenu.log` if it is there.

## Open the menu

1. Open the cheat console (Ctrl+Shift+C) and run `testingcheats true`.
2. Shift+Click the living Sim you are controlling and choose **Death...**, then a category and an option.

The categories are Accidents, Emotional, Natural and Pack-specific. A category with no options is not shown.

If **Death...** does not show, check that:

- Both files are in the `Mods` folder, and `DeathMenu.ts4script` is no more than one folder deep.
- Both options of **Game Options > Other** are still enabled, above all after a game update, and the game was restarted since.
- `testingcheats true` was run since the game was loaded.
- The Sim is one that gets the menu (see [Deaths](#deaths)): babies, infants, toddlers and sleeping Sims do not, for example.

The mod records errors, such as a missing `DeathMenu.package`, in `DeathMenu.log` (see [Version and log](#version-and-log)).

## Deaths

| Category | Death | Ages |
| --- | --- | --- |
| Accidents | Cowplant | Teen to elder |
| Accidents | Drowning | Child to elder |
| Accidents | Electrocution | Teen to elder |
| Accidents | Fire | Child to elder |
| Accidents | Meteorite | Teen to elder |
| Accidents | Vending machine | Teen to elder |
| Emotional | Anger | Young adult to elder |
| Emotional | Embarrassment | Young adult to elder |
| Emotional | Laughter | Young adult to elder |
| Natural | Elder exhaustion | Elder |
| Natural | Hunger | Teen to elder |
| Natural | Old age | Elder |
| Pack-specific > City Living | Pufferfish | Child to elder |
| Pack-specific > Cottage Living | Killer chicken | Teen to elder |
| Pack-specific > Cottage Living | Killer rabbit | Teen to elder |
| Pack-specific > Eco Lifestyle | Flies | Teen to elder |
| Pack-specific > Enchanted by Nature | Emotional starvation | Teen to elder |
| Pack-specific > For Rent | Mold | Teen to elder |
| Pack-specific > Get Famous | Denizen pond | Child to elder |
| Pack-specific > High School Years | Stink capsule | Teen to elder |
| Pack-specific > High School Years | Urban myth | Teen to elder |
| Pack-specific > Jungle Adventure | Poison | Teen to elder |
| Pack-specific > Life & Death | Crow | Teen to elder |
| Pack-specific > Lovestruck | Broken heart | Young adult to elder |
| Pack-specific > My First Pet | Rabid rodent fever | Teen to elder |
| Pack-specific > Realm of Magic | Spellcaster overload | Teen to elder |
| Pack-specific > Royalty & Legacy | Secret passageway | Teen to elder |
| Pack-specific > Seasons | Death flower | Elder |
| Pack-specific > Seasons | Freezing | Child to elder |
| Pack-specific > Seasons | Lightning | Teen to elder |
| Pack-specific > Seasons | Overheating | Child to elder |
| Pack-specific > Snowy Escape | Climbing fall | Teen to elder |
| Pack-specific > Spa Day | Steam | Teen to elder |
| Pack-specific > StrangerVille | Mother Plant | Teen to elder |
| Pack-specific > Tiny Living | Murphy bed | Teen to elder |
| Pack-specific > Vampires | Sun | Teen to elder |

Each submenu of Pack-specific is named after the pack its deaths need, and is not shown without that pack.

Picking a death kills the Sim without asking for confirmation. Save before using it if you want to keep the Sim.

Some deaths happen with an object. With a usable one on the lot, the Sim goes to it and gets the game's full death. Without it the
option stays enabled and its tooltip says what to place; the Sim still dies, but with no animation, Grim Reaper or gravestone. The
cowplant is the exception: the game refuses its death without the plant, so the option is disabled instead.

The pufferfish death depends on what the Sim is eating instead of on an object. If the Sim is eating a pufferfish dish (City Living),
it stops eating and dies with the game's full death. Otherwise the option stays enabled and its
tooltip says so; the Sim still dies, with no animation but with the Grim Reaper and a gravestone. A dish that the Sim is only about to
eat does not count.

| Death | Object needed for the full death |
| --- | --- |
| Cowplant | A hungry cowplant that is not in use, and that the Sim can reach |
| Vending machine | A vending machine that is not broken or in use, and that the Sim can reach |
| Denizen pond | A "Luminary's Exotic Water Garden" (Get Famous) that is not in use, and that the Sim can reach |
| Crow | An "Ascendant Crow" (Life & Death) that is not asleep or in use, and that the Sim can reach |
| Secret passageway | A "Secret Passageway Entrance" (Royalty & Legacy) that is not in use or killing another Sim, and that the Sim can reach |
| Mother Plant | A "The Mother" plant (StrangerVille) that is alive, calm, not fighting or in use, and that the Sim can reach |
| Murphy bed | A "Murphy Bed" (Tiny Living), with or without a love seat, that is closed and not in use, and that the Sim can reach |

The object is chosen when the option is picked. If it stops being usable while the Sim walks to it, the Sim may live, and the option
can be picked again.

Some deaths are shown disabled, with a tooltip saying what is missing, until the Sim meets what the game asks to run them:

| Death | The Sim needs to |
| --- | --- |
| Cowplant | Have a usable hungry cowplant on the lot and the Drained moodlet from a cowplant |
| Drowning | Be swimming, in a pool or in the ocean, not on a water scooter, canoe or float. A vampire must be in the ocean |
| Meteorite | Be outdoors |
| Emotional starvation, Hunger | Not be swimming or on a water scooter |
| Freezing, Overheating, Rabid rodent fever, Sun | Be out of the water |
| Anger, Embarrassment, Emotional starvation, Laughter | Not have the Mundane Calling moodlet |
| Laughter | Not have the Cringe or Shady trait |
| Laughter | Not have the Shocked Giggles moodlet |
| Anger | Not have Werebies |
| Anger | Not have an Anger Bomb, nor have had one in about the last three Sim hours |
| Freezing, Overheating | Not have the Adventure Awaits! moodlet |
| Stink capsule, Urban myth | Be a teen or have the Authentic Prankster trait |

The mod also asks the game whether it would accept each death. A death it refuses for a reason that is not in this table is shown
disabled, with the tooltip "The game does not allow this death right now.", and `DeathMenu.log` says why.

Some options run a different version of the death depending on the Sim's situation or the object, as the game itself does:

| Death | Situation | What changes |
| --- | --- | --- |
| Broken heart | The Sim recently ate shared food alone and sad | The Sim chokes instead of collapsing |
| Drowning | The Sim is swimming in the ocean | The game's ocean drowning runs |
| Electrocution | The Sim is in the jungle of Jungle Adventure | The game's jungle electrocution runs, because it refuses the usual one there |
| Murphy bed | The bed the Sim uses has a love seat | The game's death for that bed runs |

The menu only offers the deaths the Sim's age allows, as the game's own tuning for each death sets them, with these exceptions:

- Old age and elder exhaustion are offered to elders only, although the tuning allows them from teen on.
- Death flower is offered to elders only and steam from teen on, although the tuning allows teens and children respectively. At those
  ages the game does not finish the death: the Sim does not become a ghost, and the family tree does not show it.
- Sun is offered from teen on, although the tuning allows children, whose ghost the game does not give for this death.

Babies, infants and toddlers do not see **Death...** at all, and neither does a sleeping Sim.

A Sim that the game does not allow to die does not see **Death...** either. This includes a pregnant Sim, even before the pregnancy
shows, a werewolf with Immortal Wolf, skeletons, imaginary friends and special characters such as the Grim Reaper. The same applies to
a Sim with a trait from another mod that prevents death. Servos do not see it.

During an eviction (For Rent), neither the tenant nor the property owner sees it, because the game refuses every death until it ends.

The menu also leaves out the deaths that the game does not give to the Sim's occult, or that nothing in the game would cause to it:

| Sim | Does not get |
| --- | --- |
| Vampire | Anger, Broken heart, Death flower, Denizen pond, Elder exhaustion, Embarrassment, Freezing, Hunger, Laughter, Mold, Old age, Overheating, Pufferfish, Steam, Urban myth |
| Mermaid | Denizen pond, Drowning, Pufferfish |
| Werewolf | Anger |
| Fairy | Hunger |
| PlantSim | Mold |
| Sim that drank a Potion of Immortality | Old age |

Spellcasters, aliens and other Sims get the same deaths as a human, apart from the ones below.

Some deaths are offered to one occult only, and no other Sim sees them or their submenu:

| Sim | Its own death |
| --- | --- |
| Vampire | Sun |
| Spellcaster | Spellcaster overload |
| Fairy | Emotional starvation |

## Known limitations

Every option runs one of the game's own death interactions. None of them is imitated, so where the game cannot run the full death,
the mod does not fill in what is missing.

These options do not always run the full death, with its animation, Grim Reaper and gravestone:

| Death | When | What is missing | Why |
| --- | --- | --- | --- |
| Vending machine, Denizen pond, Crow, Secret passageway, Mother Plant, Murphy bed | Without a usable object | Animation, Grim Reaper and gravestone | The game's interaction is played on the object |
| Mother Plant | Always | Grim Reaper | The game's death has none |
| Pufferfish | The Sim is not eating a pufferfish dish | Animation | The animation uses the dish |
| Killer chicken, Climbing fall | Always | The chicken or the climbing route: the animation plays on the ground | The game starts them from those, and the mod runs the death alone |
| Killer rabbit | Always | The rabbit is not visible | Same, with the rabbit |

These deaths of human Sims are not offered:

| Death | Why |
| --- | --- |
| Death in sleep (Life & Death) | The game hides the mod's menu on a sleeping Sim, and this death needs one |
| Research machine (Discover University) | The Sim dies on the nearest chair instead of the machine, with the cause of elder exhaustion |
| The three deaths made for servos | Servos do not see the menu. Their secret passageway death never ended in tests, and by the game's data none leaves a ghost |

The deaths of pets, horses and foxes, of ghosts that move on and of the Reaper career are out of scope too.

## Version and log

Open the in-game console and run `deathmenu.version` to display the installed mod version.
The mod writes `DeathMenu.log` beside `DeathMenu.ts4script`, even when the archive is one folder deep.
If that folder cannot be written, it falls back to the user's home folder. The log starts fresh on each game launch.

## Development

Building requires Python 3.7.x because the game cannot load bytecode compiled with other versions.

Run this command from the repository root to create `dist/DeathMenu.ts4script`, `dist/DeathMenu.package` and the download with both,
`dist/DeathMenu.zip`:

```
python build.py
```

## License

Death Menu is released under the [MIT License](LICENSE).
