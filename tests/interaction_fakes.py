"""Fakes and builders shared by the tests of the death interaction."""

import functools
from types import ModuleType, SimpleNamespace
from typing import Any, Callable, Generator

from death_menu import death_catalog
from death_menu import menu_categories


PIE_MENU = "pie_menu"


# Class responsibility: Stand in for the game's flexmethod, which passes the class and the instance, or None, to a method.
class FakeFlexMethod:
    def __init__(self, function: Callable) -> None:
        """Keep the method to bind."""
        self.function = function

    def __get__(self, instance: Any, owner: type) -> Callable:
        """Bind the method to the class and to the instance, which is None when read from the class."""
        return functools.partial(self.function, owner, instance)


# Class responsibility: Stand in for the game's ImmediateSuperInteraction, which tests cannot import.
class FakeImmediateSuperInteraction:
    def __init__(self, aop: Any, context: Any, **kwargs: Any) -> None:
        """Accept the arguments the game passes when it creates an interaction."""

    @classmethod
    def _test(cls, target: Any, context: Any, **kwargs: Any) -> str:
        """Stand in for the game's tests, echoing the names of the extra arguments received."""
        return "base test result {}".format(sorted(kwargs))

    def _run_interaction_gen(self, timeline: Any) -> Generator[None, None, str]:
        """Stand in for the game's run step, yielding once before it finishes."""
        yield
        return "base run result"


def make_sim(
    is_dead: bool = False,
    is_ghost: bool = False,
    age_name: str = "ADULT",
    is_death_disabled: bool = False,
    has_buff: bool = False,
) -> SimpleNamespace:
    """Build a fake Sim with the given life state and the name of its age."""
    age = SimpleNamespace(name=age_name)
    sim_info = SimpleNamespace(
        is_dead=is_dead, is_ghost=is_ghost, age=age, is_death_disabled=lambda: is_death_disabled, has_trait=lambda _: False
    )
    return SimpleNamespace(sim_info=sim_info, has_buff=lambda _: has_buff)


def make_context(sim: SimpleNamespace, source: str = PIE_MENU) -> SimpleNamespace:
    """Build a fake interaction context for the acting Sim."""
    return SimpleNamespace(sim=sim, source=source, SOURCE_PIE_MENU=PIE_MENU)


def run_to_end(generator: Generator[Any, Any, Any]) -> Any:
    """Exhaust a generator and return its result."""
    try:
        while True:
            next(generator)
    except StopIteration as stop:
        return stop.value


def make_entry(
    death_id: str = "fire", native_interaction_id: int = 123, ages: Any = ("ADULT",), conditions: Any = (), target: Any = None
) -> death_catalog.DeathEntry:
    """Build a catalog entry for an Accidents death that allows the given ages and needs the given conditions."""
    return death_catalog.DeathEntry(
        death_id,
        0x1,
        menu_categories.ACCIDENTS,
        native_interaction_id,
        frozenset(ages),
        conditions=conditions,
        target=target,
    )


def make_interaction(death_interaction: ModuleType, entry: death_catalog.DeathEntry) -> Any:
    """Create the interaction for a catalog entry, acting on a fake Sim."""
    interaction = death_interaction.DeathMenuInteraction(None, None, entry=entry)
    interaction.target = make_sim()
    return interaction
