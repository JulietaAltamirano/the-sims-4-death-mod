import json
from pathlib import Path

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu import pack_modules


STRINGS = Path(__file__).resolve().parents[1] / "package" / "strings" / "en-us.json"


def test_no_entry_is_dropped_from_the_catalog() -> None:
    """When the catalog is built from the listed entries, none of them is dropped."""
    assert death_catalog.build_catalog(pack_modules.ENTRIES) == pack_modules.ENTRIES


def test_every_name_key_has_an_english_text() -> None:
    """When the string table is read, each entry's name key has a non-empty English text."""
    texts = {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}

    for entry in pack_modules.ENTRIES:
        assert texts[entry.name_key_id].strip()


def test_fire_entry_matches_the_game_tuning() -> None:
    """When the entries are read, fire is an Accidents death running death_Fire for the five ages the tuning allows."""
    fire = {entry.death_id: entry for entry in pack_modules.ENTRIES}["fire"]

    assert fire.name_key_id == 0xA089CDF2
    assert fire.category == menu_categories.ACCIDENTS
    assert fire.native_interaction_id == 77372
    assert fire.ages == {"CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER"}


def test_electrocution_entry_matches_the_game_tuning() -> None:
    """When the entries are read, electrocution is an Accidents death running death_Electrocution for teens and older."""
    electrocution = {entry.death_id: entry for entry in pack_modules.ENTRIES}["electrocution"]

    assert electrocution.name_key_id == 0x4568B340
    assert electrocution.category == menu_categories.ACCIDENTS
    assert electrocution.native_interaction_id == 8650
    assert electrocution.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}


def test_hunger_entry_matches_the_game_tuning() -> None:
    """When the entries are read, hunger is a Natural death running death_Hunger for teens and older."""
    hunger = {entry.death_id: entry for entry in pack_modules.ENTRIES}["hunger"]

    assert hunger.name_key_id == 0x550F8E53
    assert hunger.category == menu_categories.NATURAL
    assert hunger.native_interaction_id == 13299
    assert hunger.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}


def test_old_age_entry_is_offered_to_elders_only() -> None:
    """When the entries are read, old age is a Natural death running death_OldAge for elders only."""
    old_age = {entry.death_id: entry for entry in pack_modules.ENTRIES}["old_age"]

    assert old_age.name_key_id == 0x23E184A2
    assert old_age.category == menu_categories.NATURAL
    assert old_age.native_interaction_id == 13300
    assert old_age.ages == {"ELDER"}


def test_elder_exhaustion_entry_is_offered_to_elders_only() -> None:
    """When the entries are read, elder exhaustion is a Natural death running death_ElderExhaustion for elders only."""
    elder_exhaustion = {entry.death_id: entry for entry in pack_modules.ENTRIES}["elder_exhaustion"]

    assert elder_exhaustion.name_key_id == 0x9EB7C44A
    assert elder_exhaustion.category == menu_categories.NATURAL
    assert elder_exhaustion.native_interaction_id == 9316
    assert elder_exhaustion.ages == {"ELDER"}
