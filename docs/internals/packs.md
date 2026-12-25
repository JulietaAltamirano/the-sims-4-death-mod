# Packs

Verified facts about the game's internal code. See [the index](../internals.md).

## Checking whether a pack is available

Read on 2026-12-25 from `core/sims4/common.py` and `core/enum.py`. Every script file cited in this section has the same bytecode
in builds `1.130.60.1030` and `1.130.87.1020`.

- `sims4.common.Pack` (`enum.Int`) lists `BASE_GAME` and every `EP*`, `GP*`, `SP*` and `FP*` pack.
- `Pack.name_to_value.get(name)` returns the member, or `None` for an unknown name. `Pack(name)` raises `ValueError` for an
  unknown name and accepts a number as text.
- `sims4.common.is_available_pack(pack)` returns `False` for a pack in `unloaded_packs`, and otherwise the native
  `_zone.is_available_pack(pack)`. `unloaded_packs` holds the packs skipped with the `--skip_packs` launch argument
  (`core/sims4/tuning/merged_tuning_manager.py`, read in build `1.130.60.1030`).
- `sims4.common.are_packs_available(packs)` is true when **any** of the packs is available, not all of them. The game's own
  `required_packs` attributes follow the same rule (for example `is_valid_pack`, `simulation/objects/components/__init__.py`).
- The native `_zone` module has three separate checks: `is_entitled_pack` (owned), `is_installed_pack` and `is_available_pack`.
  The game's scripts call only the last one to know whether pack content can be used.
- The check already works while scripts are imported (`simulation/animation/posture_manifest_constants.py`).
- When a pack is unloaded, `definition_manager._prune_definitions_cache` drops the objects whose pack fails `is_available_pack`.

Confirmed in-game on 2026-12-04 in build `1.130.60.1030`:

- `is_available_pack` is true for the base game and 116 packs, and false for `SP19`, `SP27`, `GP13` to `GP20` and `SP85` to
  `SP99`. So iterating over `Pack` does not list the available packs.

Confirmed in-game on 2026-12-25 in build `1.130.87.1020`, turning EP05, EP10 and EP12 off and then on again in Pack Selection:

- `is_available_pack` is false for each of the three while it is off, and true again after it is turned on.
- While they are off, these death interactions are not loaded: `death_Overheat` and `death_ElderExhaustion_DeathFlower` (EP05),
  `death_ClimbingRoute` (EP10), and `death_StinkBomb` and `death_UrbanMyth` (EP12). `death_Frozen`, which the base game also
  defines, stays loaded.
- The "Guerdon Goods Vending Machine" can still be bought in Build Mode.

## Turning packs off

- Since the [patch of 2025-08-19](https://simscommunity.info/2025/08/19/sims-4-update-patch-notes-aug19/), the main menu has
  **Game Options > Pack Selection**. It covers expansions, game packs, stuff packs and kits. The patch notes say it always
  requires a restart.
- A pack turned off there stays installed, so being installed does not mean being available.

## Source pack of a tuning resource

Read from the code of build `1.130.60.1030`:

- The pack is the `group` field of the resource key; group `0` is the base game. Each pack's combined tuning file carries its
  pack as the key group, and the loader passes it on (`core/sims4/tuning/merged_tuning_manager.py`).
- Tuning classes are registered with group `0`. When the original group is not `0`, the instance manager keeps the original key
  in `remapped_keys`, under the registered key (`core/sims4/tuning/instance_manager.py`). So the source pack is
  `manager.remapped_keys.get(tuning_class.resource_key).group`, and no entry means the base game.
- Some tuning classes also define `additional_pack`, which is separate from the source pack.
- `DeathType` values do not identify the pack of a death: the game maps values from `8192` on to a pack
  (`core/sims4/tuning/dynamic_enum.py`), and most pack death types are below that.

Confirmed in-game on 2026-12-04 in build `1.130.60.1030`:

- The `remapped_keys` lookup gives GP04 for `death_Vampire_Sun`, EP03 for `death_Pufferfish`, EP05 for `death_Overheat`, SP16
  for `death_MurphyBed` and the base game for `death_Hunger`.
- Interactions added by mods also give the base game.

## Packs that deaths need

Read on 2026-12-25 from the combined tuning of the base game and of every pack, build `1.130.87.1020`:

- A loaded death interaction does not prove that the pack of its death is available: `death_Frozen` (`182162`) and
  `death_Electrocution_Lightning` (`186301`) are defined by the base game and by EP05, and `death_SteamRoom` (`119504`) by the
  base game and by GP02.
- No death interaction is defined by more than one pack.
- `simStoryChapter_AccidentalDeath` (`279026`), which kills neighbors, has an `additional_pack_requirement` per death type:
  `Frozen` and `Overheat` EP05, `Sun` GP04, `WitchOverload` GP08, `ClimbingRoute` EP10, `KillerRabbit` and `KillerChicken` EP11,
  and `BrokenHeart` EP16.
- `death_SecretPassageway_Cuckoo_HumanoidRobot` (`500600`), defined by EP21, requires `trait_Humanoid_Robots_MainTrait`
  (`218444`), which only EP08 defines. It is the only death interaction of a pack that was found to require another pack.
- EP17 can cause the deaths of `death_SteamRoom`, `death_Frozen` and `death_Electrocution_Lightning` at random
  (`randomWeightedLoot_EP17World_RiverStyx_DeathPicker`, `380380`), with no check of their pack.
