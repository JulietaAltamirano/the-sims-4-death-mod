import pytest

from death_menu import death_catalog
from death_menu import pack_modules


VAMPIRE = death_catalog.VAMPIRE
MERMAID = death_catalog.MERMAID

# Death id and the occults it excludes, as the TS4M-34 analysis defines them. Every death is listed, so a new one has to state its own.
EXCLUSIONS = {
    "fire": (),
    "electrocution": (),
    "drowning": (MERMAID,),
    "meteorite": (),
    "vending_machine": (),
    "cowplant": (),
    "laughter": (VAMPIRE,),
    "anger": (VAMPIRE, death_catalog.WEREWOLF),
    "embarrassment": (VAMPIRE,),
    "hunger": (VAMPIRE, death_catalog.FAIRY),
    "old_age": (VAMPIRE, death_catalog.POTION_OF_IMMORTALITY),
    "elder_exhaustion": (VAMPIRE,),
    "pufferfish": (VAMPIRE, MERMAID),
    "lightning": (),
    "death_flower": (VAMPIRE,),
    "overheating": (VAMPIRE,),
    "freezing": (VAMPIRE,),
    "denizen_pond": (VAMPIRE, MERMAID),
    "flies": (),
    "falling": (),
    "killer_chicken": (),
    "killer_rabbit": (),
    "stink_capsule": (),
    "urban_myth": (VAMPIRE,),
    "mold": (VAMPIRE, death_catalog.PLANT_SIM),
    "broken_heart": (VAMPIRE,),
    "crow": (),
    "secret_passageway": (),
    "mother_plant": (),
    "murphy_bed": (),
    "steam": (VAMPIRE,),
    "poison": (),
    "rodent_fever": (),
    "sun": (),
    "spellcaster_overload": (),
    "emotional_starvation": (),
}

# Death id and the only occult that sees it. A death that is not listed requires none.
REQUIRED_OCCULTS = {
    "sun": VAMPIRE,
    "spellcaster_overload": death_catalog.SPELLCASTER,
    "emotional_starvation": death_catalog.FAIRY,
}


def test_every_death_is_in_the_table() -> None:
    """When the entries are read, they are exactly the ones whose exclusions the table states."""
    assert {entry.death_id for entry in pack_modules.load_entries()} == set(EXCLUSIONS)


@pytest.mark.parametrize("death_id", list(EXCLUSIONS))
def test_death_excludes_the_occults_of_the_table(death_id: str) -> None:
    """When the entry of a death is read, it excludes and requires exactly the occults of the tables."""
    entry = {entry.death_id: entry for entry in pack_modules.load_entries()}[death_id]

    assert entry.excluded_occults == frozenset(EXCLUSIONS[death_id])
    assert entry.required_occult == REQUIRED_OCCULTS.get(death_id)
