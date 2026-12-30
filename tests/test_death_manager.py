from types import SimpleNamespace
from typing import List
from unittest.mock import Mock

import pytest
import services
import sims4.resources

from death_menu import death_manager
from death_menu import log


DEATH_ID = 123


def test_living_sim_is_not_rejected() -> None:
    """When the Sim is alive, not a ghost and not dying, no rejection reason is returned."""
    assert death_manager.rejection_reason(
        is_dead=False, is_ghost=False, is_dying=False, is_death_disabled=False, has_no_deaths_buff=False
    ) is None


@pytest.mark.parametrize(
    "is_dead, is_ghost, is_dying, is_death_disabled, has_no_deaths_buff",
    [
        (True, False, False, False, False),
        (False, True, False, False, False),
        (False, False, True, False, False),
        (False, False, False, True, False),
        (False, False, False, False, True),
        (True, True, True, True, True),
    ],
    ids=["dead", "ghost", "dying", "death_disabled", "no_deaths_buff", "every_state"],
)
def test_sim_that_cannot_die_is_rejected(
    is_dead: bool, is_ghost: bool, is_dying: bool, is_death_disabled: bool, has_no_deaths_buff: bool
) -> None:
    """When the Sim is dead, a ghost, dying, not allowed to die, in an eviction, or all of them, a rejection reason is returned."""
    assert death_manager.rejection_reason(
        is_dead=is_dead,
        is_ghost=is_ghost,
        is_dying=is_dying,
        is_death_disabled=is_death_disabled,
        has_no_deaths_buff=has_no_deaths_buff,
    )


@pytest.mark.parametrize(
    "death_interaction, expected",
    [(SimpleNamespace(), True), (None, False)],
    ids=["with_death_interaction", "without_death_interaction"],
)
def test_dying_state_follows_the_game_death_marker(
    monkeypatch: pytest.MonkeyPatch, death_interaction: object, expected: bool
) -> None:
    """When the game reports a death interaction for the Sim, it is dying; when it reports none, it is not."""
    sim = SimpleNamespace()
    get_death_interaction = Mock(return_value=death_interaction)
    monkeypatch.setattr(death_manager, "get_death_interaction", get_death_interaction)

    assert death_manager.is_dying(sim) is expected
    get_death_interaction.assert_called_once_with(sim)


@pytest.fixture
def messages(monkeypatch: pytest.MonkeyPatch) -> List[str]:
    """Capture the log messages instead of writing them to a file."""
    written: List[str] = []
    monkeypatch.setattr(log, "log", written.append)
    return written


@pytest.fixture
def native_death(monkeypatch: pytest.MonkeyPatch) -> object:
    """Load a fake death interaction, and mock the context, the priority and the dying marker."""
    interaction = object()
    manager = SimpleNamespace(types={("interaction", DEATH_ID): interaction})
    monkeypatch.setattr(services, "get_instance_manager", lambda manager_type: manager)
    monkeypatch.setattr(sims4.resources, "get_resource_key", lambda instance_id, manager_type: ("interaction", instance_id))
    monkeypatch.setattr(death_manager, "InteractionContext", Mock(name="InteractionContext"))
    monkeypatch.setattr(death_manager, "Priority", Mock(name="Priority"))
    # The default mock would report a death interaction, so every Sim would look like it is dying.
    monkeypatch.setattr(death_manager, "get_death_interaction", Mock(return_value=None))
    return interaction


def make_sim(is_dead: bool = False, is_ghost: bool = False, push_result: object = True) -> SimpleNamespace:
    """Build a fake Sim with the given life state, whose push returns the given result."""
    return SimpleNamespace(
        sim_info=SimpleNamespace(is_dead=is_dead, is_ghost=is_ghost, is_death_disabled=lambda: False),
        push_super_affordance=Mock(return_value=push_result),
        has_buff=lambda _: False,
    )


def test_accepted_death_is_pushed_like_the_debug_death(native_death: object, messages: List[str]) -> None:
    """When a living Sim is given a loaded death, it is pushed with no target, from the pie menu, as critical, and logged."""
    sim = make_sim()

    assert death_manager.request_death(sim, DEATH_ID) is True

    context_class = death_manager.InteractionContext
    context_class.assert_called_once_with(sim, context_class.SOURCE_PIE_MENU, death_manager.Priority.Critical)
    sim.push_super_affordance.assert_called_once_with(native_death, None, context_class.return_value)
    assert messages == ["Death {} pushed on {!r}".format(DEATH_ID, sim.sim_info)]


@pytest.mark.parametrize(
    "is_dead, is_ghost, is_dying, reason",
    [
        (True, False, False, "already dead"),
        (False, True, False, "a ghost"),
        (False, False, True, "already dying"),
    ],
    ids=["dead", "ghost", "dying"],
)
def test_rejected_death_is_not_pushed(
    native_death: object,
    messages: List[str],
    monkeypatch: pytest.MonkeyPatch,
    is_dead: bool,
    is_ghost: bool,
    is_dying: bool,
    reason: str,
) -> None:
    """When the Sim is dead, a ghost or dying, nothing is pushed, the reason is logged and False is returned."""
    sim = make_sim(is_dead=is_dead, is_ghost=is_ghost)
    monkeypatch.setattr(death_manager, "is_dying", Mock(return_value=is_dying))

    assert death_manager.request_death(sim, DEATH_ID) is False

    sim.push_super_affordance.assert_not_called()
    assert reason in messages[0]


def test_death_that_is_not_loaded_is_not_pushed(native_death: object, messages: List[str]) -> None:
    """When the game has no interaction with the given id, nothing is pushed, it is logged and False is returned."""
    sim = make_sim()

    assert death_manager.request_death(sim, DEATH_ID + 1) is False

    sim.push_super_affordance.assert_not_called()
    assert messages == ["Death {} not pushed: the interaction is not loaded.".format(DEATH_ID + 1)]


def test_death_with_an_object_is_pushed_on_it(native_death: object, messages: List[str]) -> None:
    """When a death is given an object, it is pushed with that object as its target."""
    sim = make_sim()
    target_object = Mock(name="object")

    assert death_manager.request_death(sim, DEATH_ID, target_object) is True

    sim.push_super_affordance.assert_called_once_with(native_death, target_object, death_manager.InteractionContext.return_value)


def test_refused_push_logs_the_reason_of_the_game(native_death: object, messages: List[str]) -> None:
    """When the game refuses the push, the reason of its test result is logged and False is returned."""
    refusal = Mock(name="EnqueueResult")
    refusal.__bool__ = Mock(return_value=False)
    refusal.test_result.reason = "Death is disabled."
    sim = make_sim(push_result=refusal)

    assert death_manager.request_death(sim, DEATH_ID) is False

    assert messages == ["Death {} not pushed: Death is disabled.".format(DEATH_ID)]


def test_error_while_pushing_is_logged_and_not_raised(native_death: object, messages: List[str]) -> None:
    """When the push raises an error, the traceback is logged and False is returned."""
    sim = make_sim()
    sim.push_super_affordance.side_effect = RuntimeError("push failed")

    assert death_manager.request_death(sim, DEATH_ID) is False

    assert "RuntimeError: push failed" in messages[0]


def make_refusal(reason: str) -> Mock:
    """Build a fake failed test result of the game with the given reason."""
    result = Mock(name="TestResult")
    result.__bool__ = Mock(return_value=False)
    result.reason = reason
    return result


def test_death_the_game_accepts_has_no_refusal_reason(native_death: object, messages: List[str]) -> None:
    """When the game's test passes, there is no reason, the test gets the push's arguments and nothing is pushed."""
    sim = make_sim()
    sim.test_super_affordance = Mock(return_value=True)
    target_object = Mock(name="object")

    assert death_manager.game_refusal_reason(sim, DEATH_ID, target_object) is None

    context_class = death_manager.InteractionContext
    context_class.assert_called_once_with(sim, context_class.SOURCE_PIE_MENU, death_manager.Priority.Critical)
    sim.test_super_affordance.assert_called_once_with(native_death, target_object, context_class.return_value)
    sim.push_super_affordance.assert_not_called()
    assert messages == []


def test_death_the_game_refuses_returns_its_reason(native_death: object, messages: List[str]) -> None:
    """When the game's test fails, its reason is returned."""
    sim = make_sim()
    sim.test_super_affordance = Mock(return_value=make_refusal("Death is disabled."))

    assert death_manager.game_refusal_reason(sim, DEATH_ID) == "Death is disabled."


def test_death_that_is_not_loaded_is_refused(native_death: object, messages: List[str]) -> None:
    """When the game has no interaction with the given id, a reason is returned and no test is run."""
    sim = make_sim()
    sim.test_super_affordance = Mock()

    assert death_manager.game_refusal_reason(sim, DEATH_ID + 1) == "The interaction is not loaded."

    sim.test_super_affordance.assert_not_called()


def test_error_while_asking_the_game_is_logged_and_does_not_refuse(native_death: object, messages: List[str]) -> None:
    """When the game's test raises an error, the traceback is logged and no reason is returned."""
    sim = make_sim()
    sim.test_super_affordance = Mock(side_effect=RuntimeError("test failed"))

    assert death_manager.game_refusal_reason(sim, DEATH_ID) is None

    assert "RuntimeError: test failed" in messages[0]


@pytest.mark.parametrize("has_buff", [True, False], ids=["with_the_buff", "without_it"])
def test_no_deaths_buff_is_read_from_the_sim(native_death: object, has_buff: bool) -> None:
    """When the buff is loaded, the answer is whether the Sim has it."""
    services.get_instance_manager(None).types[("interaction", death_manager.NO_DEATHS_BUFF_ID)] = object()

    assert death_manager.has_no_deaths_buff(SimpleNamespace(has_buff=lambda _: has_buff)) is has_buff


def test_no_deaths_buff_that_is_not_loaded_is_not_on_the_sim(native_death: object) -> None:
    """When the game has not loaded the buff, no Sim has it."""
    assert death_manager.has_no_deaths_buff(SimpleNamespace(has_buff=lambda _: True)) is False
