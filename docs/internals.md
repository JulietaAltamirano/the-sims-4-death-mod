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

## Tuning tests

Read on 2026-12-23 from the code of build `1.130.60.1030`. Each file cited has the same bytecode in build `1.130.87.1020`.

- In a `sim_info` test, `ages` set to `specified` with no list takes its `default_enum_list`: `TEEN`, `YOUNGADULT`, `ADULT` and
  `ELDER`. `species` set to `specified` with an empty entry takes its `enum_default`, `HUMAN`. The test applies to `Actor` unless
  `who` names another participant (`simulation/sims/sim_info_tests.py`).
- A `buff` test applies to `Actor` by default. It fails when the subject has a buff of its `blacklist`, and a `whitelist` requires
  at least one of its buffs (`simulation/sims/sim_info_tests.py`).
- A `state` test applies to `Object` by default. Read from the bytecode, because the file does not decompile
  (`simulation/event_testing/state_tests.py`).
- A `swim_location` test applies to `Actor` and defaults to `swim_in_pool`, which passes only while the Sim is in a pool
  (`simulation/sims/swim_location_test.py`).
- In a `location` test, `is_outside` enabled with no value is `True`: the subject must have no roof over them.
  `is_on_active_lot` enabled with no value is also `True` (`simulation/world/world_tests.py`).
- When a Sim's commodity reaches its `commodity_failure` threshold, the game tries its `failure_interactions` in order. It pushes each
  with `sim.push_super_affordance(affordance, None, context)`, `SOURCE_SCRIPT` and `Priority.Critical`, and stops at the first
  that succeeds (`simulation/statistics/commodity.py`).
- When an elder ages up, `_age_up_elder` pushes the `old_age_interaction` of the species' `AGING_DATA` the same way. For an NPC
  with no instance, it sets that interaction's death type as an off-lot death instead (`simulation/sims/aging/aging_mixin.py`).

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

## Base game deaths

Read on 2026-12-23 from `Data/Simulation/SimulationDeltaBuild0.package` of build `1.130.87.1020`. A point that names a script file
was read from the code of build `1.130.60.1030`, which has the same bytecode in `1.130.87.1020`.
The package holds the 20 `DeathSuperInteraction` of the base game tuning, including the 10 of `SimulationFullBuild0.package`.
These 16 set a death type. The tests and triggers below cover the first 11 rows; the last 5 were not traced in detail.

| Interaction | Id | Death type (value) | Ghost trait | Ages of its `sim_info` test |
| --- | --- | --- | --- | --- |
| `death_Fire` | `77372` | `Fire` (72) | `trait_ghost_Fire` (`101676`) | `CHILD` to `ELDER` |
| `death_Electrocution` | `8650` | `Electrocution` (67) | `trait_ghost_Electrocution` (`101681`) | Default |
| `death_Drown` | `103463` | `Drown` (73) | `trait_ghost_Drown` (`103599`) | `CHILD` to `ELDER` |
| `death_Hunger` | `13299` | `Hunger` (64) | `trait_ghost_Hunger` (`101683`) | Default |
| `death_OldAge` | `13300` | `Old Age` (65) | `trait_ghost_OldAge` (`101685`) | Default |
| `death_Laughter` | `9297` | `Laughter` (69) | `trait_ghost_Laugher` (`101684`) | `YOUNGADULT` to `ELDER` |
| `death_Anger` | `9252` | `Anger` (68) | `trait_ghost_Anger` (`101679`) | `YOUNGADULT` to `ELDER` |
| `death_Embarrassment` | `32314` | `Embarrassment` (71) | `trait_ghost_Embarrassment` (`101682`) | `YOUNGADULT` to `ELDER` |
| `death_Cowplant` | `13298` | `Cowplant` (66) | `trait_ghost_Cowplant` (`101704`) | Default |
| `death_ElderExhaustion` | `9316` | `ElderExhaustion` (70) | `trait_ghost_ElderExhaustion` (`101680`) | Default |
| `death_Meteorite` | `286935` | `Meteorite` (91) | `trait_Ghost_Meteorite` (`294292`) | Default |
| `Death_Drowning_Ocean` | `211504` | `Drown` (73) | `trait_ghost_Drown` (`103599`) | `CHILD` to `ELDER` |
| `death_Electrocution_Lightning` | `186301` | `Lightning` (81) | `trait_Ghost_Lightning` (`186331`) | Default |
| `death_Frozen` | `182162` | `Frozen` (79) | `trait_ghost_Frozen` (`182185`) | `CHILD` to `ELDER` |
| `death_SteamRoom` | `119504` | `Steam` (74) | `trait_ghost_Steam` (`119951`) | `CHILD` to `ELDER` |
| `death_VendingMachine` | `249705` | `VendingMachine` (87) | `trait_Ghost_VendingMachine` (`249747`) | Default |

- Default: the test has `ages` with no list, so it allows `TEEN` to `ELDER` (see "Tuning tests"). Every one of these tests requires
  `HUMAN`.
- The death types and their values come from `DeathType._elements` (module tuning `interactions.utils.death_enums`), and the ghost
  traits from `DEATH_TYPE_GHOST_TRAIT_MAP` (module tuning `interactions.utils.death`).
- A pack's combined tuning also defines three of them: EP05 defines `death_Electrocution_Lightning` and `death_Frozen`, and GP02
  defines `death_SteamRoom`.
- In the first 11, `tests` passes for a playable Sim, or for an NPC on the active lot.
- Of the first 11, all but `death_Cowplant` have in `test_globals` `testSet_SelfOrNone` (`39374`), `testSet_PregnantDisallow`
  (`25731`), a blacklist of `buff_Death_WontDoDeathInteractions` (`360603`) and `buff_Death_WontDoDeathSoloInteractions` (`117010`),
  and the pack test sets `testSet_NoRobots` (`228130`, EP08) and `testSetInstance_EP20_IF_Disallow` (`464033`, EP20).
  `death_Cowplant` has `testSet_PregnantDisallow`, `testSetInstance_EP20_IF_Disallow`, the `360603` blacklist and a blacklist of
  `trait_Humanoid_Robots_MainTrait` (`218444`, EP08).

Other tests and triggers of the first 11:

- `death_Fire`: no other test. `fire_OnFire` (`40870`) continues into it.
- `death_Electrocution`: blacklists `region_Destination_Jungle` (`173593`, GP06) and `trait_Humanoid_Robots_MainTrait`. It is the first
  of the `failure_interactions` of `Commodity_Death_Electrocution` (`8938`), which fails at 100. The repair interactions of electrical
  objects run `loot_Death_Electrocution_Outcome` (`8936`) and `loot_Repair_Death_Electrocution_Periodic` (`8932`), and the sabotage
  interactions run the second one. Both raise that commodity only while the Sim has `buff_Death_Electrocution_Warning` (`8686`) or
  one of two EP17 buffs.
- `death_Drown`: requires `posture_Swim` (`39398`) and a default `swim_location` test, so the Sim must be swimming in a pool. It
  blacklists `trait_OccultVampire` (`149527`, GP04) and `trait_OccultMermaid` (`199043`, EP07).
  `oceanSwimming_Reactions_Drown_WaterVehicleExit` (`223188`) is the first of the `failure_interactions` of `motive_Energy` and of
  `motive_Hunger`. In a pool it continues into `death_Drown`, and in the ocean into `Death_Drowning_Ocean`.
- `death_Hunger`: prohibits `posture_Swim` and `posture_WaterScooter` (`199821`). It is in the `failure_interactions` of
  `motive_Hunger` (`16656`), after `223188` and two EP07 interactions for mermaids.
- `death_OldAge`: blacklists `trait_OccultVampire`, `trait_Cauldron_Potion_Immortality` (`214389`, GP08) and
  `trait_OccultWerewolf_ImmortalWolf` (`290521`, GP12). The `HUMAN` entry of `AGING_DATA` (module tuning `sims.aging.aging_tuning`)
  has `Death_OldAge_TestLocation` (`214259`) as `old_age_interaction`. It continues into `death_OldAge`, or, in the ocean, into
  `Death_OldAge_RoutetoShore` (`214275`), which continues into `death_OldAge`. One more branch continues into `420875`, which is not
  in the base game tuning.
- `death_Anger`, `death_Laughter` and `death_Embarrassment`: the mixer `Emotion_Failure_Idle` (`25937`), referenced by the hidden mood
  buffs, continues into `death_Anger` when the Sim has `MoodBuff_Hidden_Enraged` (`12840`) or `MoodBuff_Hidden_HotHead3` (`27320`),
  into `death_Laughter` with `MoodBuff_Hidden_Hysterical` (`12843`), and into `death_Embarrassment` with `MoodBuff_Hidden_Mortified`
  (`12848`). All three blacklist `trait_OccultVampire` and `buff_FairyJourney_Mortal` (`441510`, EP19). `death_Anger` also blacklists
  `trait_OccultWerewolf_Manifested` (`276221`, GP12), two GP12 buffs and one EP13 buff, and tests
  `commodity_Fame_Quirk_EmotionBomb_Anger` (`200818`, EP06). `death_Laughter` also blacklists `trait_Cringe` (`341153`, EP15) and
  has `testSet_trait_Shady_ImmuneToDeathByLaughter` (`396505`, EP18).
- `death_Cowplant`: its `target_type` is `OBJECT`. A `state` test requires `Hunger_3_Hungry` (`15231`) on `Object`, and a `buff`
  test requires `Buff_Drained` (`12396`) or one of two EP17 buffs. Its animation, `object_Cowplant_Death` (`11661`), has the
  `target_name` `cowplant`. `object_Cowplant` (`14847`) lists it in `_super_affordances`.
- `death_ElderExhaustion`: blacklists `trait_OccultVampire`. It is the only `failure_interactions` entry of
  `Commodity_Death_ElderExhaustion` (`9451`), which fails at 100. `loot_Death_ElderExhaustion_Periodic` (`9317`) and its swimming
  (`105995`) and WooHoo (`483310`) variants raise it while the Sim has `buff_Death_ElderExhaustion_Warning` (`9448`). They do so
  for an `ELDER`, and for `TEEN` to `ELDER` with `skill_Fitness` (`16659`) at level 3 or lower. Workout, jogging, swimming and
  WooHoo interactions run these loots.
- `death_Meteorite`: requires the Sim to be outdoors (`location` test with `is_outside`). It is the only `failure_interactions`
  entry of `commodity_Death_Meteorite` (`294214`), which fails at 0. `loot_Death_Meteorite` (`294293`) adds that commodity at its
  maximum. The `small_Telescope_Mixers_*` mixers run it, inside the interactions of `object_Telescope_Small` (`286639`). The
  object definitions of `object_Telescope_Small` are in `Data/Client/ClientDeltaBuild0.package`.

Pushing them on a Sim, read from the same tuning. Of the first 11, only `death_Fire` was tried in-game (see "Death interactions"):

- The game itself pushes `death_Hunger`, `death_Electrocution`, `death_ElderExhaustion` and `death_Meteorite` with
  `push_super_affordance(affordance, None, context)` through `commodity_failure`, and `Death_OldAge_TestLocation` through aging
  (see "Tuning tests").
- None of the first 11 requires a target object, a posture or a place, except three:
  - `death_Drown` requires the Sim to be swimming in a pool.
  - `death_Meteorite` requires the Sim to be outdoors.
  - `death_Cowplant` requires a cowplant in the hungry state as its target object, which a push with target `None` does not give.

The last 5 rows:

- No base game tuning pushes or continues into `death_SteamRoom`.
- `223188` continues into `Death_Drowning_Ocean` only after a `swim_location` test with `swim_in_ocean`.
- `vendingMachine_Interactions_Shake_PlayerSim` (`248742`) continues into `death_VendingMachine`. The base game tuning offers it on
  `object_VendingMachine_EF60` (`369615`). The other `object_VendingMachine_*` objects are defined in the combined tuning of EP10,
  except `object_VendingMachine_HighSchool` (`286962`, EP12).

Also in the base game tuning:

- `rescueNeglectedInfant` (`275360`), `rescueNeglectedToddler` (`155605`), `rescueNeglectedChild` (`98476`) and `death_Netherworld`
  (`103810`), the other 4 `DeathSuperInteraction`, have `death_info` disabled (`Set_To_Minimum_LOD`), so they set no death type.
  The tunable's description says that the Sim does not become a ghost and is moved to a hidden household with its LOD set to
  minimum (`simulation/interactions/utils/death_interactions.py`).
- The animation state machines of the 16 deaths are in `Data/Client/ClientDeltaBuild0.package`.
- `debugDeathInteraction` (`276046`, class `DebugDeathInteraction`) lists 38 death interactions in `death_options`, including the
  16. It is tuned with `debug` set to `True`.
