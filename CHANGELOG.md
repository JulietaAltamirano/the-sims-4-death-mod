# Changelog

## 1.0.0 - Unreleased

Tested with game build `1.130.87.1020`.

### Added

- MIT license.

## 0.9.0 - 2027-01-01

### Added

- Spanish texts for the menu, its categories, options and tooltips, shown with the game in Spanish. They use the game's
  own terms where it has them.
- English texts with the game in any other language, where the menu showed without names.

## 0.8.0 - 2026-12-31

### Added

- "Sun" option in Vampires, for vampires that are teens or older. It is disabled while the Sim swims.
- "Spellcaster overload" option in Realm of Magic, for spellcasters that are teens or older.
- "Emotional starvation" option in Enchanted by Nature, for fairies that are teens or older. It is disabled while the Sim
  swims, is on a water scooter or has the Mundane Calling moodlet.

### Changed

- The "Death..." menu is not offered on a Sim that the game does not allow to die, such as a werewolf with Immortal Wolf or a
  pregnant Sim, even before the pregnancy shows.
- The "Death..." menu is not offered on a servo.
- The "Death..." menu is not offered on a tenant or a property owner during an eviction.
- Vampires, mermaids, werewolves, fairies, PlantSims and Sims that drank a Potion of Immortality are no longer offered the deaths
  that do not happen to them.
- "Drowning" is disabled on a vampire unless it swims in the ocean.
- "Drowning" is disabled on a Sim on a water scooter, a canoe or a float.
- "Hunger" is disabled while the Sim swims or is on a water scooter.
- "Anger", "Embarrassment" and "Laughter" are disabled on a Sim with the Mundane Calling moodlet.
- "Laughter" is disabled on a Sim with the Cringe or Shady trait.
- "Laughter" is disabled on a Sim with the Shocked Giggles moodlet, "Anger" on a Sim with Werebies, and "Freezing" and
  "Overheating" on a Sim with the Adventure Awaits! moodlet.
- "Anger" is disabled on a Sim with an Anger Bomb, and for a while after its moodlet is gone.
- A death that the game refuses to the Sim at that moment is disabled, with a tooltip, instead of doing nothing when picked.

## 0.7.0 - 2026-12-29

### Added

- "Vending machine" option in Accidents, for teens and older. The Sim goes to a working vending machine on the lot; without one the
  option has a tooltip saying what to place, and the Sim dies without the animation, the Grim Reaper or a gravestone.
- "Denizen pond" option in Get Famous, for children and older. The Sim goes to a denizen pond on the lot.
- "Crow" option in Life & Death, for teens and older. The Sim goes to an awake crow on the lot.
- "Secret passageway" option in Royalty & Legacy, for teens and older. The Sim goes to a secret passageway on the lot.
- "Mother Plant" option in StrangerVille, for teens and older. The Sim goes to a calm Mother Plant on the lot. The game has no
  Grim Reaper for this death.
- "Murphy bed" option in Tiny Living, for teens and older. The Sim goes to a closed Murphy bed on the lot, with or without a
  love seat.
- "Cowplant" option in Accidents, for teens and older. A drained Sim goes to a hungry cowplant on the lot; the option is disabled,
  with a tooltip saying why, without a cowplant the Sim can reach, a hungry one or the Drained moodlet.
- "Pufferfish" option in City Living, for children and older. A Sim eating a pufferfish dish stops eating and dies; any other one
  dies without the animation.

## 0.6.0 - 2026-12-27

### Added

- Deaths that need packs are only offered when all of those packs are available, checked each time the game starts.
- A submenu per pack inside Pack-specific, shown only with its pack.
- "Killer chicken" and "Killer rabbit" options in Cottage Living, for teens and older.
- "Flies" option in Eco Lifestyle, for teens and older.
- "Mold" option in For Rent, for teens and older.
- "Stink capsule" and "Urban myth" options in High School Years, for teens and older, disabled unless the Sim is a teen or has the
  Authentic Prankster trait.
- "Poison" option in Jungle Adventure, for teens and older.
- "Broken heart" option in Lovestruck, for young adults and older.
- "Rabid rodent fever" option in My First Pet, for teens and older, disabled while the Sim is in the water.
- "Death flower" option in Seasons, for elders only.
- "Lightning" option in Seasons, for teens and older.
- "Freezing" and "Overheating" options in Seasons, for children and older, disabled while the Sim is in the water.
- "Climbing fall" option in Snowy Escape, for teens and older.
- "Steam" option in Spa Day, for teens and older.

### Changed

- "Drowning" also works while the Sim swims in the ocean.
- "Electrocution" also works in the jungle of Jungle Adventure.
- An error in one group of deaths or in one death is logged, and the other deaths are still offered.

## 0.5.0 - 2026-12-25

### Added

- "Electrocution" option in Accidents, for teens and older.
- "Drowning" option in Accidents, for children and older, disabled unless the Sim is swimming in a pool.
- "Meteorite" option in Accidents, for teens and older, disabled unless the Sim is outdoors.
- "Laughter", "Anger" and "Embarrassment" options in Emotional, for young adults and older.
- "Hunger" option in Natural, for teens and older.
- "Old age" and "Elder exhaustion" options in Natural, for elders only.

### Changed

- The "Death..." menu is not offered on a Sim whose pregnancy is showing.

## 0.4.0 - 2026-12-23

### Changed

- The menu is built from a death catalog instead of a hand-written list. Fire is the first entry of the catalog.
- The menu only offers the deaths the Sim's age allows, so babies, infants and toddlers no longer see it.

### Removed

- The two temporary test options, in Natural and in Pack-specific, and the temporary test pack category.

## 0.3.0 - 2026-12-17

### Added

- "Fire" option in the Accidents submenu, the first real death: it runs the game's own death by fire on the controlled Sim.

### Changed

- The "Death..." menu is not offered on a Sim that is dying.

### Removed

- The two temporary test options of Accidents.

## 0.2.0 - 2026-12-16

### Added

- "Death..." menu on the controlled living Sim, opened with Shift+Click while `testingcheats` is on.
- Submenu categories in that menu: Accidents, Emotional, Natural, Supernatural and Pack-specific. Categories with no options are not shown.
- Temporary test options in that menu, which write a line to `DeathMenu.log`.
- `DeathMenu.package`, created by `build.py`, with the menu and its English texts.

## 0.1.0 - 2026-12-13

### Added

- Initial project structure with the `death_menu` package.
- Build script (`build.py`) that compiles the mod with Python 3.7 and creates `DeathMenu.ts4script`.
- Console command `deathmenu.version` that shows the installed mod version.
- Log file (`DeathMenu.log`) that records the mod version and startup errors.
