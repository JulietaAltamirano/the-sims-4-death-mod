# Deaths

Verified facts about the game's internal code. See [the index](../internals.md).

## Death interactions

Read on 2026-12-16 from the code of build `1.130.60.1030`:

- The game's `DebugDeathInteraction` gives a death from a pie menu option: it creates
  `InteractionContext(sim, InteractionContext.SOURCE_PIE_MENU, Priority.Critical)` and calls
  `sim.push_super_affordance(death_interaction, None, context)`. A failed push is falsy, and `result.test_result.reason` carries
  the reason when the test refused it (`simulation/interactions/utils/death_interactions.py`).
- `sim.test_super_affordance(death_interaction, target, context)` runs the test of that push and returns its `TestResult` without
  queueing anything (`simulation/sims/sim.py`, read on 2026-12-30 from the bytecode).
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

- Default: the test has `ages` with no list, so it allows `TEEN` to `ELDER` (see [Tuning tests](tuning-tests.md)).
  Every one of these tests requires `HUMAN`.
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

Confirmed in-game on 2026-12-25 in build `1.130.87.1020`:

- `death_Electrocution`, `death_Hunger`, `death_OldAge`, `death_Laughter`, `death_Anger`, `death_Embarrassment` and
  `death_ElderExhaustion`, pushed on a Sim from a pie menu option without their natural trigger, each run the whole death: the
  Grim Reaper arrives, the Sim becomes a ghost, and a gravestone or urn is created. The family tree shows the cause, also after
  saving and reloading.
- The same holds for `death_Drown`, pushed on a Sim swimming in a pool, and `death_Meteorite`, pushed on a Sim outdoors.

Confirmed in-game on 2026-12-27 in build `1.130.87.1020`: `Death_Drowning_Ocean`, pushed the same way on a Sim swimming in the ocean,
also runs the whole death, with the Grim Reaper.

Confirmed in-game on 2026-12-28 in build `1.130.87.1020`, pushing each one on a Sim from a script:

- `death_VendingMachine`, with a vending machine as the target, runs the whole death: the Sim walks to it, and the Grim Reaper arrives. The
  machine does not need to be stuck. It tips over and ends upright.
- `death_VendingMachine` with no target ends at once with `FinishingType.TRANSITION_FAILURE`, and the Sim dies a few minutes later, with no
  animation, Grim Reaper or gravestone.
- `death_Cowplant`, with a hungry cowplant as the target and on a Sim with `Buff_Drained`, runs the whole death. With no target the push is
  refused (`no target object found!`), and the Sim lives.

Confirmed in-game on 2026-12-28 in build `1.130.87.1020`, pushing `death_VendingMachine` on a Sim with a vending machine as the target:

- The game does not fall back to the death with no target. If the machine passed as the target has no route to it, or another Sim is using
  it, the interaction ends with `FinishingType.TRANSITION_FAILURE`, and the Sim lives. To have the Sim die then, the death has to be pushed
  with no target.
- If the machine is deleted while the Sim walks to it, the interaction is `RESET`, and the Sim dies with no animation, Grim Reaper or
  gravestone. Resetting the machine with a testing cheat at that moment also leaves the death with no animation.
- Build mode cannot be opened while a Sim is dying.

Pushing them on a Sim, read from the same tuning:

- The game itself pushes `death_Hunger`, `death_Electrocution`, `death_ElderExhaustion` and `death_Meteorite` with
  `push_super_affordance(affordance, None, context)` through `commodity_failure`, and `Death_OldAge_TestLocation` through aging
  (see [Tuning tests](tuning-tests.md)).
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

## Objects of the vending machine and cowplant deaths

Read on 2027-01-01 from the combined tuning of the base game and of every pack, build `1.130.87.1020`.

These object tunings list the interaction that leads to the death in `_super_affordances`: `248742` for the vending machines, and
`death_Cowplant` for the cowplants.

| Object tuning | Id | Pack |
| --- | --- | --- |
| `object_VendingMachine_EF60` | `369615` | Base game |
| `vendingMachine_HotFoodAndDrink` | `248484` | EP10 |
| `vendingMachine_ColdDrinkAndSnack` | `248485` | EP10 |
| `object_VendingMachine_Misc` | `248487` | EP10 |
| `object_VendingMachine_Gachapon_Default` | `248488` | EP10 |
| `object_VendingMachine_Gachapon_Light` | `248489` | EP10 |
| `object_vendingMachine_Gachapon_Snow` | `248490` | EP10 |
| `object_VendingMachine_Gachapon_Youth` | `248491` | EP10 |
| `object_VendingMachine_HighSchool` | `286962` | EP12 |
| `object_Cowplant` | `14847` | Base game |
| `object_Cowplant_EP17World` | `392332` | EP17 |
| `object_cowplant_EP17World_Reward` | `402638` | EP17 |

`Brokenness_Broken` (`15076`) is the object state value of a broken object.

## Deaths and pregnancy

Read on 2026-12-23 from the code of build `1.130.60.1030` and the combined tuning of build `1.130.87.1020`.
How test sets and `state` tests behave is in [Tuning tests](tuning-tests.md).

- `testSet_PregnantDisallow` (`25731`, `TestSetInstance`) has four groups of one `state` test each, on `Actor`, `LESS_OR_EQUAL`:
  `Pregnant_NotShowing` (`15300`) and three ids that are not in the base game tuning (`169217`, `169224`, `323120`).
- The `Pregnant` state (`15297`) has these values, each the middle of its range unless a default is tuned
  (`CommodityBasedObjectStateValue`, `simulation/objects/components/state.py`):

| Value | Id | Range of the commodity |
| --- | --- | --- |
| `Pregnant_NotPregnant` | `15299` | up to 0.00005 |
| `Pregnant_NotShowing` | `15300` | 0.00005 to 25 |
| `Pregnant_FirstTrimester` | `15298` | 25 to 49, default 25 |
| `Pregnant_SecondTrimester` | `15301` | 49 to 73 |
| `Pregnant_ThirdTrimester` | `15302` | 73 to 97 |
| `Pregnant_InLabor` | `75273` | 97 to 100 |

- So in the base game the test set passes for a human who is not pregnant or whose pregnancy is not showing yet, and fails from
  the first trimester on. A death that has it in `test_globals` cannot be pushed on a Sim from the first trimester on.
- `sim_info.is_pregnant` is true for the whole pregnancy, including while it is not showing, so it does not stand for this rule.
- Read on 2026-12-26: the pregnancy also forbids the Sim to die, whatever its stage. `enable_pregnancy` adds `trait_isPregnant` (`16854`),
  the tuned value of `PREGNANCY_TRAIT`, when the pregnancy starts, and that trait has `can_die` set to `False`
  (`simulation/sims/pregnancy/pregnancy_tracker.py`; see [Death exceptions](death-exceptions.md)). So a push is refused before the test
  set starts to fail. Not checked in-game.

Confirmed in-game on 2026-12-25 in build `1.130.87.1020`: `testSet_PregnantDisallow`, run with a `SingleSimResolver`, passes
while a Sim's pregnancy is not showing and fails once it shows.

## Ghost traits and age

Read on 2026-12-26 from the bytecode of build `1.130.60.1030` and the combined tuning of build `1.130.87.1020`.

- When a Sim dies, `_set_death_type` adds the trait that `DEATH_TYPE_GHOST_TRAIT_MAP` gives for the death type, and does not look at the
  result (`simulation/interactions/utils/death.py`).
- A trait with `ages` is only added to a Sim of one of those ages. For any other, `can_add_trait` returns `False` and only logs it at the
  info level (`simulation/traits/trait_tracker.py`, `is_valid_trait` in `simulation/traits/traits.py`).
- So a death can accept a Sim that its ghost trait refuses. The Sim then has the death type, but `sim_info.is_ghost` is false.
- The ages of the ghost trait cover those of the interaction in every death of a human Sim with a death type, except these:

| Interaction | Ages of its `sim_info` test | Ghost trait | Ages of the trait |
| --- | --- | --- | --- |
| `death_OldAge` (`13300`) | `TEEN` to `ELDER` | `trait_ghost_OldAge` (`101685`) | `ELDER` |
| `death_Solo_Career_Reaper_Premades_OldAge` (`420549`, EP17) | `TEEN` to `ELDER` | Same | `ELDER` |
| `death_ElderExhaustion_DeathFlower` (`190745`, EP05) | `TEEN` to `ELDER` | `trait_Ghost_DeathFlower` (`190748`) | `ELDER` |
| `death_SteamRoom` (`119504`) | `CHILD` to `ELDER` | `trait_ghost_Steam` (`119951`) | `TEEN` to `ELDER` |
| `death_Vampire_Sun` (`151542`, GP04) | `CHILD` to `ELDER` | `trait_ghost_Vampire_Sun` (`151547`) | `TEEN` to `ELDER` |

Confirmed in-game on 2026-12-26 in build `1.130.87.1020`: after `death_ElderExhaustion_DeathFlower` on two adults and `death_SteamRoom` on
a child, the family tree does not show the death, not even after saving and reloading. After `death_SteamRoom` on an adult, it does.
