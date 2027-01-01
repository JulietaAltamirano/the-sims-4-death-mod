# Pack deaths

Verified facts about the game's internal code. See [the index](../internals.md).

Read on 2026-12-26 from the combined tuning of the base game and of every pack, build `1.130.87.1020`. Not checked in-game, except where
stated. How the tests behave is in [Tuning tests](tuning-tests.md), and the common tests of deaths are in [Deaths](deaths.md).

The packs define 53 `DeathSuperInteraction` that the base game does not: 33 for human Sims, 13 for animals, 3 for ghosts that move on
and 4 for the Reaper career.

## Deaths with no target object

Their `target_type` is `ACTOR`, and none of their tests looks at an object. "Default" ages are `TEEN` to `ELDER`.

| Interaction | Id | Pack | Death type | Ages | Other tests |
| --- | --- | --- | --- | --- | --- |
| `death_SteamRoom` | `119504` | GP02, base game | `Steam` | `CHILD` to `ELDER` | Not `trait_OccultVampire_Manifested` |
| `death_Vampire_Sun` | `151542` | GP04 | `Sun` | `CHILD` to `ELDER` | Not a ghost, nor in or on water (see below) |
| `death_Poison` | `176190` | GP06 | `Poison` | Default | None |
| `death_Electrocution_Jungle` | `182673` | GP06 | `Electrocution` | Default | Only in `region_Destination_Jungle` (`173593`) |
| `death_WitchOverload` | `216969` | GP08 | `WitchOverload` | Default | None |
| `death_Overheat` | `183022` | EP05 | `Overheat` | `CHILD` to `ELDER` | Awake, not in swimmable water, not `478659` |
| `death_Frozen` | `182162` | EP05, base game | `Frozen` | `CHILD` to `ELDER` | Awake, not in swimmable water, not `478659` |
| `death_Electrocution_Lightning` | `186301` | EP05, base game | `Lightning` | Default | Only a playable Sim |
| `death_ElderExhaustion_DeathFlower` | `190745` | EP05 | `DeathFlowerArrangement` | Default | Not `trait_OccultVampire` |
| `death_Solo_HumanoidRobot` | `220401` | EP08 | `NONE` | Default | Only `trait_Humanoid_Robots_MainTrait` |
| `death_Flies` | `231091` | EP09 | `Flies` | Default | None |
| `death_ClimbingRoute` | `250185` | EP10 | `ClimbingRoute` | Default | None |
| `death_AnimalObjects_Chicken_DeadOnGround` | `267938` | EP11 | `KillerChicken` | Default | None |
| `death_AnimalObjects_KillerRabbit_debug` | `259990` | EP11 | `KillerRabbit` | Default | None |
| `death_StinkBomb` | `284361` | EP12 | `StinkBomb` | Default | None |
| `death_UrbanMyth` | `284362` | EP12 | `UrbanMyth` | Default | None |
| `death_MoldSystem` | `343783` | EP15 | `MoldSystem` | Default | None |
| `death_BrokenHeart` | `377381` | EP16 | `BrokenHeart` | `YOUNGADULT` to `ELDER` | Not `trait_OccultVampire`, nor buff `381333` |
| `death_BrokenHeart_FoodSharing` | `377382` | EP16 | `BrokenHeart` | `YOUNGADULT` to `ELDER` | Not `trait_OccultVampire`; needs `381333` |
| `death_EmotionalStarvation` | `444409` | EP19 | `EmotionalStarvation` | Default | Not swimming, on a water scooter, nor buff `441510` |
| `death_RodentDisease` | `181916` | SP14 | `RodentDisease` | Default | Not in swimmable water |

- "Awake" is a blacklist of `MoodBuff_Hidden_Asleep` (`27147`). "Not in swimmable water" is a negated `wading_interval_test` with
  `swim_here`. `478659` is `buff_Getaway_Hidden_ActivityCategory_Outdoor` (EP20). Despite its name it has `visible` set to `True`: the
  player sees it as the moodlet "Adventure Awaits!".
- `death_Vampire_Sun` prohibits `posture_Swim`, `posture_floating`, `posture_WaterScooter` and `posture_IslandCanoe`.
- `381333` is `buff_Death_BrokenHeart_DepressedFoodSharing`, and `441510` is `buff_FairyJourney_Mortal`.
- When a death is defined by the base game too, the row describes the base game's copy, which is the one loaded: its source pack in-game
  is the base game. The copy of EP05 and GP02 is older and only in their full build.
- All of them have `testSet_PregnantDisallow` and `testSetInstance_EP20_IF_Disallow`. All but the killer rabbit and
  `death_Solo_HumanoidRobot` have `testSet_NoRobots`.
- `death_Pufferfish` (`132534`) and `Death_Pufferfish_Seated` (`132609`), of EP03, also have the target type `ACTOR`, but their
  animation needs the dish (`carry_target_name` is `consumable`). They allow `CHILD` to `ELDER`.
- The animation of `death_AnimalObjects_KillerRabbit_debug` has the `target_name` `animalRabbit`.

Confirmed in-game on 2026-12-26 and 2026-12-27 in build `1.130.87.1020`:

- These deaths, pushed with no target on a Sim from a pie menu option, without their natural trigger, each run the whole death: the
  Grim Reaper arrives, the Sim becomes a ghost, and a gravestone or urn is created. The family tree shows the cause, also after saving
  and reloading: `death_SteamRoom` (on an adult), `death_Poison`, `death_Electrocution_Lightning`,
  `death_ElderExhaustion_DeathFlower` (on an elder), `death_Flies`, `death_ClimbingRoute`,
  `death_AnimalObjects_Chicken_DeadOnGround`, `death_AnimalObjects_KillerRabbit_debug` and `death_MoldSystem`.
- Pushed that way, `death_ClimbingRoute` and `death_AnimalObjects_Chicken_DeadOnGround` play on the ground, with no climbing route or
  chicken. `death_AnimalObjects_KillerRabbit_debug` plays its animation with no rabbit visible.

Confirmed in-game on 2026-12-30 in build `1.130.87.1020`:

- `death_Vampire_Sun` on a vampire, `death_WitchOverload` on a spellcaster and `death_EmotionalStarvation` on a fairy, pushed with no
  target from a pie menu option, without their natural trigger, each run the whole death: the Grim Reaper arrives, the Sim becomes a
  ghost, and a gravestone or urn is created. The family tree shows the cause, also after saving and reloading.
- `death_Vampire_Sun` pushed that way also runs at night and indoors.
- A Sim on a water scooter, a canoe or a float has the routing surface `SURFACETYPE_POOL`, like a swimming Sim.

## Deaths with a target object

Their `target_type` is `OBJECT`. The animations of all but `death_Elder_DeathInSleep` name that object in `target_name`.

| Interaction | Id | Pack | Death type | Ages | Object that offers them or their trigger |
| --- | --- | --- | --- | --- | --- |
| `death_Pufferfish_SeatedAtSurface` | `132535` | EP03 | `Pufferfish` | `CHILD` to `ELDER` | The dish |
| `death_DenizenDrown` | `199283` | EP06 | `Drown` | `CHILD` to `ELDER` | `object_DenizenPond` (`192062`) |
| `death_ElderExhaustion_ResearchMachine_Seated` | `228451` | EP08 | `ElderExhaustion` | Default | `219279`, `228997` |
| `death_Cowplant_HumanoidRobot` | `229340` | EP08 | `NONE` | Default | `object_Cowplant` (`14847`) and two of EP17 |
| `death_AnimalObjects_KillerRabbit` | `259988` | EP11 | `KillerRabbit` | Default | `object_animalObjects_wild_rabbit` (`256949`) |
| `death_PetCrow` | `375454` | EP17 | `Crow` | Default | `animalObject_PetCrow` (`382820`), `421273` |
| `death_Elder_DeathInSleep` | `389655` | EP17 | `Old Age` | `ELDER` | The bed the Sim sleeps in |
| `death_SecretPassageway_Cuckoo` | `474922` | EP21 | `SecretPassageway` | Default | `object_SecretPassageway` (`474326`) |
| `death_SecretPassageway_Cuckoo_HumanoidRobot` | `500600` | EP21 | `NONE` | Default | Same |
| `death_MotherPlant` | `204098` | GP07 | `MotherPlant` | Default | `object_motherPlant` (`201744`) |
| `death_MurphyBed` | `228326` | SP16 | `MurphyBed` | Default | `228102`, `228687` |
| `death_MurphyBed_NoLoveseat` | `231080` | SP16 | `MurphyBed` | Default | Same |
| `death_MurphyBed_debug` | `230792` | SP16 | `MurphyBed` | Default | Same |

- Only `death_Cowplant_HumanoidRobot` tests the state of its object, with the same tests as `death_Cowplant`.
- `death_DenizenDrown` and `death_ElderExhaustion_ResearchMachine_Seated` blacklist `trait_OccultVampire`.
- `death_Elder_DeathInSleep` has the trait blacklist of `death_OldAge`. `SI_DeathInSleep_Start` (`420875`) continues into it.

The ids of the table are object tuning ids, and the English name in the catalog is another one. Read from the game files of build
`1.130.87.1020`:

| Object tuning | English catalog name |
| --- | --- |
| `192062` | Luminary's Exotic Water Garden |
| `382820` | Grim Standard Ascendant Crow |
| `421273` (`animalObject_PetCrow_World`) | Grim Deluxe Ascendant Crow |
| `474326` | Secret Passageway Entrance |
| `201744` | The Mother |
| `228102` | 'Now You See It, Now You Don't' Murphy Bed Loveseat Combo |
| `228687` | 'Now You See It, Now You Don't' Murphy Bed |

Confirmed in-game on 2026-12-29 in build `1.130.87.1020`: the only crow found in Build/Buy was the Grim Deluxe Ascendant Crow, and
`death_PetCrow` runs on it.

Confirmed in-game on 2026-12-28 in build `1.130.87.1020`, pushing each one on a Sim from a script, without its natural trigger.

With the object as the target:

- `death_DenizenDrown`, `death_PetCrow`, `death_SecretPassageway_Cuckoo`, `death_MurphyBed`, `death_MurphyBed_NoLoveseat` and
  `death_MotherPlant` run the whole death: the Sim walks to the object from elsewhere on the lot, the animation plays, the Sim becomes a
  ghost, and a gravestone or urn is created. The family tree shows the cause, also after saving and reloading. The Grim Reaper arrives in
  all of them but `death_MotherPlant`.
- The object does not need the state that the trigger of its death asks for: the clock had not been tampered with and the pond was empty.
  The crow was away when the death was pushed, and came back while the Sim walked. The Mother Plant was alive and calm, with no battle.
- `death_MurphyBed_NoLoveseat` also runs on the bed with the love seat.
- `death_ElderExhaustion_ResearchMachine_Seated` does not use its target: the Sim sat on a chair away from the machine and played the
  death there.
- `death_SecretPassageway_Cuckoo_HumanoidRobot`, on a servo, had not ended after 240 Sim minutes: the servo stayed on the ground, and no
  Grim Reaper arrived.

With no target:

- `death_DenizenDrown`, `death_PetCrow`, `death_SecretPassageway_Cuckoo`, `death_MurphyBed_NoLoveseat` and `death_MotherPlant` end at once
  with `FinishingType.TRANSITION_FAILURE`, and the Sim dies 2 to 4 Sim minutes later, with no animation, Grim Reaper or gravestone. The Sim
  is a ghost, and the family tree shows the cause.
- `death_Pufferfish_SeatedAtSurface` also plays no animation, but the Grim Reaper arrives and a gravestone or urn is created.
- `death_Pufferfish` kills the Sim, and the game logs `ValueError: carry target not defined` (`carry_elements.py`).

Death in sleep:

- `SI_DeathInSleep_Start`, pushed on a sleeping elder with `sim.posture.target`, the bed, as the target, runs about 52 Sim minutes and then
  continues into `death_Elder_DeathInSleep`. The Grim Reaper arrives, the Sim becomes a ghost, a gravestone or urn is created, and the
  death type is `Old Age`.
- `get_death_interaction` is `None` until `death_Elder_DeathInSleep` is queued, so until then the Sim does not count as dying.

## State values of the target objects

Read on 2027-01-01 from the combined tuning of every pack, build `1.130.87.1020`. These object state values say that an object of a
death is busy or cannot take part in it. The names come from the tuning; what each state blocks was not traced.

| State value | Id | Pack | Object |
| --- | --- | --- | --- |
| `motherplant_Vitals_Values_Dead` | `204485` | GP07 | Mother Plant |
| `motherplantEnrage_Values_Rage` | `204713` | GP07 | Mother Plant |
| `motherplant_Fight_Values_FightInProgress` | `204718` | GP07 | Mother Plant |
| `murphy_Bed_Values_Open` | `228113` | SP16 | Murphy bed |
| `animalObjects_StateValues_PetCrow_Sleep` | `381843` | EP17 | Crow |
| `secretPassageway_Death_Active` | `475157` | EP21 | Secret passageway |

## What causes them

- A commodity whose `commodity_failure` lists the death: `commodity_Death_Temperature_Burning` (`182175`) and `_Freezing` (`182176`),
  `commodity_Buff_Object_SteamRoom_Exposure` (`119409`), `commodity_Vampire_SunExposure` (`151449`), eight `commodity_Poisoned_*`,
  `commodity_Death_MoldSystem` (`343782`), `commodity_Death_BrokenHeart` (`377380`), `commodity_Motive_FairyOccult_EmotionalAppetite`
  (`420035`), `commodity_Object_Minor_Pet_Cage_Rodent_Disease` (`185283`) and `commodity_HumanoidRobot_DeathTimer` (`222669`).
- An interaction that continues into the death when it goes wrong. Most need a warning buff from an earlier failure: climbing needs an
  injury, flies need `buff_TrashUpdate_Swatted` (`232252`), and the rabbit needs one of its attack buffs.
- `testSet_TeenPranks_AgeorTrait` (`292270`) limits the pranks that cause `death_StinkBomb` and `death_UrbanMyth` to teens, or to Sims with
  `trait_TeenPranks_Prankster` (`292269`).
- The two interactions that cause the Murphy bed deaths give them no weight for a child.
- The bed decides which Murphy bed death can happen. `murphyBed_PutDown` (`228121`), which leads to `death_MurphyBed` through
  `murphyBed_PutDownFail` (`230863`), requires `murphy_Bed_LoveSeat_Values_Enabled` (`228917`). `murphyBed_PutDown_NoLoveseat` (`231076`),
  which leads to `death_MurphyBed_NoLoveseat` through `231078`, requires any other value.
- `loot_Death_Pufferfish_DeathChance` (`134979`) starts the pufferfish death by setting `commodity_Death_Pufferfish` (`135086`) to its
  minimum, by chance. At -1 the commodity adds `buff_Death_Pufferfish_CancelPutDown` (`134978`), and with that buff the dish's
  `generic_consume_food` (`13433`) exits naturally. Confirmed in-game on 2026-12-28: setting it to -1 while the Sim eats the dish makes
  the game start `death_Pufferfish_SeatedAtSurface`, and the whole death runs.
- Confirmed in-game on 2026-12-29 in build `1.130.87.1020`: while a Sim eats the pufferfish dish (`133527`), at a table or standing,
  `sim.si_state` holds a `generic_consume_food` whose target has that id as `guid64`; a meal that is only queued is not there. Setting
  the commodity then ends the meal before the dish is finished, and the whole death runs.
- `si_Touching_GiveGift_FlowerArrangement_ScentDeathFlower` (`187645`) continues into `death_ElderExhaustion_DeathFlower` on the Sim that
  receives the flower. If that Sim is a `TEEN`, `YOUNGADULT` or `ADULT` and not a ghost, it continues into
  `flowerArrangement_ScentResponse_DeathFlower` (`186879`) instead, which is not a death.

Confirmed in-game on 2026-12-27 in build `1.130.87.1020`:

- `death_Overheat`, `death_Frozen`, `death_RodentDisease`, `death_StinkBomb` and `death_UrbanMyth`, pushed with no target on a Sim from
  a pie menu option, without their natural trigger, each run the whole death: the Grim Reaper arrives, the Sim becomes a ghost, and a
  gravestone or urn is created. The family tree shows the cause, also after saving and reloading.
- The same holds for `death_Overheat` and `death_Frozen` on a child.
- The same holds for `death_Electrocution_Jungle`, pushed on a Sim in the jungle region, and for `death_BrokenHeart` and
  `death_BrokenHeart_FoodSharing`, the second pushed on a Sim with `381333`.
- "Not in swimmable water" also covers a pool: a push of `death_Overheat` or `death_Frozen` on a Sim swimming in one is refused. The
  refusal reported a water height of 2.875 and the wading interval 0.4 to 1.27.
