# Sim and object state

Verified facts about the game's internal code. See [the index](../internals.md).

Read on 2027-01-01 from the code of build `1.130.87.1020`. Every file cited has the same bytecode in build `1.130.60.1030`. Paths
without an archive name are inside `simulation/`.

## Objects on the lot

- `services.object_manager()` returns the object manager of the current zone, or `None` with no zone (`services/__init__.py`).
- `object_manager.valid_objects()` returns a list of the objects that have no hidden flag (`objects/object_manager.py`).
- `guid64` of an object is its object tuning id, and that of an interaction's `affordance` is its tuning id. It is the attribute
  that every instanced tuning class carries (`core/sims4/tuning/instances.py`).
- `obj.position` is the translation of its transform (`objects/client_object_mixin.py`). It is a `Vector3` of the native `_math`
  module, so `magnitude_squared` is not in the script archives (`core/sims4/math.py`).
- `obj.is_on_active_lot()` is true when the persistence group of the object is `PersistenceGroups.OBJECT`
  (`objects/game_object.py`).
- `obj.is_in_inventory()` is true when the object has an inventory type, and `False` for an object that cannot be in an inventory
  (`objects/components/inventory_item.py`).
- `obj.self_or_part_in_use` is true when the object has a reservation or one of its parts is in use
  (`reservation/reservation_mixin.py`).
- `obj.is_connected(sim)` asks whether the Sim can reach the object (`objects/script_object.py`).
- `obj.state_value_active(state_value)` is true when the object's current value of that value's state is that value
  (`StateComponent`, `objects/components/state.py`).

## Where a Sim is

- `services.current_region()` returns the region of the current zone, or `None` with no zone (`services/__init__.py`).
- `SurfaceType` has `SURFACETYPE_UNKNOWN = 0`, `SURFACETYPE_WORLD = 1`, `SURFACETYPE_OBJECT = 2` and `SURFACETYPE_POOL = 3`
  (`routing/__init__.py`). `sim.routing_surface` is the surface of the Sim's location, or that of its parent (`sims/sim.py`).
- `sim.in_pool` is true when the Sim's location, or its parent's, is a pool in build mode. It is `False` on an object surface
  (`objects/script_object.py`).
- `sim.is_outside` is `is_location_outside` for the position and the level of the routing surface. It returns `None` when that
  raises `RuntimeError` (`objects/game_object.py`).
- `sim.is_hidden()` is true while the object has a hidden flag (`objects/game_object.py`).

## Posture, buffs and traits

- `sim.posture_state.aspects` is the tuple of the body, left, right and back postures, or empty when only the body is specified
  (`sims/sim.py`, `postures/posture_state.py`). `aspect.posture_type` is the class of the posture, which is its loaded tuning
  (`postures/posture.py`).
- `sim.has_buff(buff_type)` takes the loaded buff tuning (`objects/components/buff_component.py`, `sims/sim_info_mixin.py`).
- `sim_info.has_trait(trait)` takes the loaded trait tuning and looks it up in the equipped traits (`traits/trait_tracker.py`).

## Statistics and running interactions

- `sim_info.get_tracker(statistic)` returns the tracker for the kind of the statistic, such as its commodity tracker for a
  continuous one, or `None` (`objects/components/statistic_component.py`).
- `tracker.get_statistic(statistic, add=False)` returns the statistic instance, or `None` when the Sim does not have it
  (`statistics/base_statistic_tracker.py`). `get_user_value()` returns its value converted to the scale shown to the user
  (`statistics/base_statistic.py`).
- `sim.commodity_tracker` is that of the `sim_info` (`sims/sim_info_mixin.py`). `tracker.set_value(statistic, value, add=True)`
  adds the statistic when the Sim does not have it, and sets its value (`statistics/base_statistic_tracker.py`).
- `sim.si_state` holds the Sim's super interactions that are running (`sims/sim.py`).
