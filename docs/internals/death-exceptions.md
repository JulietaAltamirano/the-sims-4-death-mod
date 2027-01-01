# Death exceptions

Verified facts about the game's internal code. See [the index](../internals.md).

Read on 2026-12-26 from the combined tuning of the base game and of every pack, build `1.130.87.1020`, and from the code of build
`1.130.60.1030`. Each file cited has the same bytecode in both builds. Not checked in-game, except where stated.

## Sims that cannot die

- A trait can set `can_die` to `False`; its default is `True` (`simulation/traits/traits.py`).
- `sim_info.is_death_disabled()` is true when any trait of the Sim has `can_die` set to `False` (`simulation/sims/aging/aging_mixin.py`).
- `DeathSuperInteraction.test` then refuses every death that has `death_info`, with the reason `{} is not allowed to die.`

These traits have it set to `False`, among others:

| Sim | Traits |
| --- | --- |
| Ghost | The 36 traits of `DEATH_TYPE_GHOST_TRAIT_MAP` |
| Pregnant | `trait_isPregnant` (`16854`) |
| Infant | `trait_infant` (`266297`) |
| Werewolf with Immortal Wolf | `trait_OccultWerewolf_ImmortalWolf` (`290521`, GP12) |
| Skeleton | `trait_Hidden_Skeleton` (`175972`, GP06), `177810`, `178437` |
| Imaginary friend | `trait_Hidden_EP20_IF` (`453528`, EP20) |
| Special characters | `trait_isGrimReaper` (`16851`), `trait_Bonehilda` (`253237`, SP18) and many more of each pack |

## Deaths that occults are refused

A death refuses an occult through a trait blacklist in its `test_globals`, directly or in a test set. This covers the deaths of human Sims
with a `death_info`, without the four of the Reaper career, which have no such test.

| Trait | Deaths that blacklist it |
| --- | --- |
| `trait_OccultVampire` (`149527`, GP04) | See the list below |
| `trait_OccultVampire_Manifested` (`153867`, GP04) | Steam |
| `trait_OccultMermaid` (`199043`, EP07) | Drowning in a pool and in the ocean |
| `trait_OccultWerewolf_Manifested` (`276221`, GP12) | Anger |
| `trait_Cauldron_Potion_Immortality` (`214389`, GP08) | Old age, death in sleep |
| `trait_Humanoid_Robots_MainTrait` (`218444`, EP08) | All but the ones listed below |

- `trait_OccultVampire`: old age, death in sleep, the three of elder exhaustion (`9316`, `190745`, `228451`), drowning in a pool and in
  the denizen pond, laughter, anger, embarrassment and the two of broken heart (`377381`, `377382`).
- `trait_Humanoid_Robots_MainTrait` is accepted by the vending machine (`249705`), the three of the Murphy bed, the two of the killer rabbit
  and the three made for it: `220401`, `229340` and `500600`. These three require the trait, have the death type `NONE` and set the
  Sim's LOD to minimum.
- A Sim with `buff_FairyJourney_Mortal` (`441510`, EP19) is refused laughter, anger, embarrassment and emotional starvation. The
  buff is a moodlet the player can see, "Mundane Calling", and lasts up to one day.
- `death_Laughter` also refuses two traits that are not occult: Cringe (`341153`, EP15) and Shady (`396064`, EP18).
- No death blacklists the traits of spellcasters, aliens, PlantSims or fairies.
- `death_Vampire_Sun`, `death_WitchOverload` and `death_EmotionalStarvation` do not require their occult: none of their tests looks at
  it. Only what causes them is limited to it.

## States that refuse a death

Read on 2026-12-30 from the combined tuning of the base game and of every pack, build `1.130.87.1020`. These refusals are tests of
the death interactions, apart from the occult blacklists above.

Some refuse almost every death:

- `buff_Death_WontDoDeathInteractions` (`360603`) refuses all of them. The roles of an eviction give it, to the tenant
  (`role_Eviction_Tenant`, `346017`) and to the landlord (`role_Eviction_Landlord`, `346018`).
- `buff_Death_WontDoDeathSoloInteractions` (`117010`) refuses all but the deaths by cowplant, vending machine, killer rabbit, secret
  passageway and Murphy bed. The role state of an arrested suspect at the police station,
  `roleState_Detective_PoliceStationArrested` (`109133`, EP01), gives it.

Others refuse particular deaths:

| Death | Refused with |
| --- | --- |
| Laughter | The moodlet "Shocked Giggles" (`372275`, EP18) |
| Anger | `buff_WerewolfCreation_Werebies1` (`288320`) or `2` (`288321`), GP12 |
| Anger | `commodity_Fame_Quirk_EmotionBomb_Anger` (`200818`, EP06) other than 0 |
| Anger | `buff_TemporaryStay_Hidden_GuestSpecial_Disaster` (`312747`, EP13) |
| Overheating, freezing | `478659` (EP20), a moodlet the player sees as "Adventure Awaits!" |
| Drowning, in a pool or the ocean | A posture other than `posture_Swim` |
| Hunger, emotional starvation | `posture_Swim` or `posture_WaterScooter` |

- `commodity_Fame_Quirk_EmotionBomb_Anger` starts at 180 and drops by 1 per Sim minute. The "Anger Bomb" moodlet shows only from 90
  up, so anger is still refused for about 90 Sim minutes after the moodlet is gone.

Confirmed in-game on 2026-12-30 in build `1.130.87.1020`, testing the push of each death:

- With `360603`, every death is refused.
- Laughter is refused with Cringe, with Shady and with "Shocked Giggles"; anger with Werebies and with the Anger Bomb commodity; and
  overheating and freezing with "Adventure Awaits!".
- On a water scooter, a canoe or a float, drowning is refused. Hunger is refused while swimming and on a water scooter. On a canoe or a
  float it is accepted, and the Sim dies.

A death can also be refused by checks that are not in its tuning, such as a buff that filters interactions.

## Occult traits

Read on 2026-12-29 from the tuning of build `1.130.87.1020`. Not checked in-game.

- Every full occult has its main trait at any age. From teen on it also has a second one, such as `trait_OccultVampire_Manifested`. A
  test that looks at the second one only matters for a death that starts at teen or later, so both give the same result there.
- The main trait of a spellcaster is `trait_Occult_WitchOccult` (`213050`, GP08), and that of a fairy is
  `trait_OccultFairy_AllAges` (`433287`, EP19). Their ids were read on 2027-01-01.
- The beast form is a trait, `trait_OccultWerewolf_WereForm` (`276222`), that the Sim has only while it is in that form.

## Occult Sims and the deaths of other causes

Read on 2026-12-29 from the tuning of build `1.130.87.1020` and the code of build `1.130.60.1030`. Not checked in-game.

- **Vampires can drown in the ocean.** `commodity_Vampire_SunExposure` (`151449`) tries the sun death first, and then `223188`, which
  continues into `Death_Drowning_Ocean` in the ocean. In a pool it continues into `death_Drown`, which refuses vampires.
- **Vampires do not die of the urban myth.** That death needs the buff `285103`. The prank `285097` is the only thing that gives it, and
  both outcomes that do have weight 0 when a vampire would receive it. The exception is a vampire with one of the two EP17 buffs that
  also allow it (`420855`, `420856`).

## Causes that occults do not have

These Sims do not reach the death by themselves, but the interaction accepts them:

- **Hunger**: `trait_OccultVampire_Manifested`, `trait_OccultFairy_TYAE` (`414620`, EP19) and `trait_Humanoid_Robots_MainTrait` have
  `motive_Hunger` (`16656`) in `initial_commodities_blacklist`, which keeps it from being added to the Sim. The first two are for teens and
  older.
- **Overheating and freezing**: `trait_OccultVampire` and `trait_OccultWerewolf_WereForm` (`276222`, GP12) give
  `buff_Temperature_Immune_To_Temperature` (`185065`), which locks the Sim's temperature.
- **Mold**: `loot_MoldSystem_Comodities_Death` (`343845`, EP15) blacklists `trait_OccultVampire_Manifested`, `trait_PlantSim` (`162668`),
  `trait_Humanoid_Robots_MainTrait` and the skeletons.

## Sims that survive a death

A death that starts can still end with the Sim alive. The outcome of the interaction is `dual`: success spares the Sim, and failure
kills it.

- The chance of success is 100 with any of these buffs, and 0 with none of them:

| Buffs | Pack |
| --- | --- |
| `Buff_GrimReaper_Spared` (`12451`) | Base game |
| `buff_Cauldron_Potion_DeathProof_Success` (`215771`) and `_Potent` (`215775`) | GP08 |
| `buff_JuiceFizzer_DrinkEffects_Kombucha_Grimbucha_*` (`236604`, `236605`, `236606`, `236614`) | EP09 |
| `buff_AnimalObjects_Chicken_GrimDefeated` (`268695`) | EP11 |
| `buff_Trait_ReaperCareer_Death` (`393556`), except in `death_OldAge` | EP17 |
| `buff_GnomeFunc_GrimScared` (`434401`) | EP19 |
| `buff_Gemology_Hematite_Immortal` (`351457`) | SP49 |

- `buff_Serums_ReapersFriend` (`104803`, EP01) sets the chance to 0 even with one of them. In `death_Cowplant`, so do `420855` and
  `420856` (`buff_Trait_ChasedByDeath_OnThinIce_*`, EP17).
- `trait_ChasedByDeath` (`384182`, EP17), on a Sim that is not a ghost, multiplies the chance by 0.2 in `death_Cowplant`, and by 0.1 in
  meteorite, vending machine, steam, poison, overload, urban myth, mold, rodent disease, killer rabbit (`259988`) and secret
  passageway (`474922`).
- `Death_Drowning_Ocean` and `death_Solo_HumanoidRobot` have a base chance of 0. `death_MotherPlant` and `death_Elder_DeathInSleep`
  have a `single` outcome. No buff spares the Sim in these four.

## Deaths that cannot reach their object

- `should_die_on_transition_failure` is true when the target of a death is the Sim itself or `None`
  (`simulation/interactions/utils/death_interactions.py`, read from the bytecode).
- When a death ends because the Sim could not get to its place, the player cancelled it or its tests failed, the Sim dies only if that
  property is true. With an object as the target, the Sim stays alive.
- A death that ends any other way without a successful outcome kills the Sim. `_exited_pipeline` then calls
  `run_death_behavior(from_reset=True)` with its default, empty `death_object_data`, so no gravestone is created.

Confirmed in-game on 2026-12-28 in build `1.130.87.1020`, with `death_VendingMachine` and the machine as the target:

- With the machine behind walls with no door, `is_connected(sim)` is false, the death ends with `FinishingType.TRANSITION_FAILURE` and the
  Sim lives.
- With another Sim using it, `self_or_part_in_use` is true, and the result is the same.
- Deleting the machine while the Sim walks to it ends the death with `FinishingType.RESET`, and the Sim dies, with no animation, Grim
  Reaper or gravestone.
