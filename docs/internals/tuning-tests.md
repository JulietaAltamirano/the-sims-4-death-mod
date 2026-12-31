# Sim ages and tuning tests

Verified facts about the game's internal code. See [the index](../internals.md).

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
- A posture test compares the `posture_type` of each of the subject's `posture_state.aspects` with the required and prohibited
  postures (`PostureTest`, `simulation/event_testing/test_variants.py`, read on 2026-12-30 from the bytecode).
- A statistic test with `must_have_stat` set to `False` compares 0 when the subject does not have the statistic
  (`StatThresholdTest`, `simulation/event_testing/statistic_tests.py`, read on 2026-12-30).
- In a `location` test, `is_outside` enabled with no value is `True`: the subject must have no roof over them.
  `is_on_active_lot` enabled with no value is also `True` (`simulation/world/world_tests.py`).
- When a Sim's commodity reaches its `commodity_failure` threshold, the game tries its `failure_interactions` in order. It pushes each
  with `sim.push_super_affordance(affordance, None, context)`, `SOURCE_SCRIPT` and `Priority.Critical`, and stops at the first
  that succeeds (`simulation/statistics/commodity.py`).
- When an elder ages up, `_age_up_elder` pushes the `old_age_interaction` of the species' `AGING_DATA` the same way. For an NPC
  with no instance, it sets that interaction's death type as an off-lot death instead (`simulation/sims/aging/aging_mixin.py`).

## Test sets and state tests

Read on 2026-12-23 from the code of build `1.130.60.1030`, not checked in-game.

- A test set passes when every test of at least one of its groups passes (`_TunableTestSetBase` and `CompoundTestList.run_tests`,
  `simulation/event_testing/tests.py`).
- Calling a `TestSetInstance` with a resolver runs it and returns its `TestResult` (`TestSetInstance.__new__`, same file).
- A `state` test fails when the subject does not have the state, unless `fallback_behavior` says otherwise; its default is
  `ALWAYS_FAIL`. Otherwise it compares the value of the subject's current state with the value of the tuned one. Read from the
  bytecode (`simulation/event_testing/state_tests.pyc`).
