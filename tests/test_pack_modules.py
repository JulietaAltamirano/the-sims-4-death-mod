import importlib
import json
import re
from pathlib import Path
from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu import pack_modules
from death_menu.death_catalog import DeathEntry
from death_menu.pack_modules import base_game


STRINGS = Path(__file__).resolve().parents[1] / "package" / "strings" / "en-us.json"


def listed_entries() -> Tuple[DeathEntry, ...]:
    """Return the entries of every listed module, in the order they are loaded."""
    modules = (importlib.import_module("death_menu.pack_modules." + name) for name in pack_modules.MODULE_NAMES)
    return tuple(entry for module in modules for entry in module.ENTRIES)


def test_no_entry_is_dropped_from_the_catalog() -> None:
    """When the catalog is built from the entries of every listed module, none is dropped, so no id or name key is repeated."""
    assert death_catalog.build_catalog(listed_entries()) == listed_entries()


def test_required_packs_are_tuples_of_pack_names() -> None:
    """When the entries of every listed module are read, each required_packs is a tuple of pack names such as EP05."""
    for entry in listed_entries():
        # ("EP05") without its comma is a string, which would be read as four packs that do not exist.
        assert isinstance(entry.required_packs, tuple), entry.death_id
        assert all(re.fullmatch(r"(EP|GP|SP|FP)\d{2}", name) for name in entry.required_packs), entry.death_id


def test_every_name_key_has_an_english_text() -> None:
    """When the string table is read, each entry's name key has a non-empty English text."""
    texts = {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}

    for entry in listed_entries():
        assert texts[entry.name_key_id].strip()


def test_every_target_has_an_english_tooltip() -> None:
    """When the string table is read, the tooltip key of each entry with a target has a non-empty English text."""
    texts = {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}

    for entry in listed_entries():
        if entry.target is not None:
            assert texts[entry.target.missing_tooltip_key_id].strip()
            if entry.target.required_state_id is not None:
                assert texts[entry.target.wrong_state_tooltip_key_id].strip()


def test_every_meal_has_an_english_tooltip() -> None:
    """When the string table is read, the tooltip key of each entry with a meal has a non-empty English text."""
    texts = {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}

    for entry in listed_entries():
        if entry.meal is not None:
            assert texts[entry.meal.missing_tooltip_key_id].strip()


def test_fire_entry_matches_the_game_tuning() -> None:
    """When the entries are read, fire is an Accidents death running death_Fire for the five ages the tuning allows."""
    fire = {entry.death_id: entry for entry in base_game.ENTRIES}["fire"]

    assert fire.name_key_id == 0xA089CDF2
    assert fire.category == menu_categories.ACCIDENTS
    assert fire.native_interaction_id == 77372
    assert fire.ages == {"CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER"}


def test_electrocution_entry_matches_the_game_tuning() -> None:
    """When the entries are read, electrocution is an Accidents death for teens and older, with a jungle variant."""
    electrocution = {entry.death_id: entry for entry in base_game.ENTRIES}["electrocution"]

    assert electrocution.name_key_id == 0x4568B340
    assert electrocution.category == menu_categories.ACCIDENTS
    assert electrocution.native_interaction_id == 8650
    assert electrocution.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}
    assert electrocution.variants == (death_catalog.DeathVariant(death_catalog.IN_JUNGLE, 182673),)


def test_drowning_entry_needs_a_swimming_sim() -> None:
    """When the entries are read, drowning is an Accidents death for children and older who swim, with an ocean variant."""
    drowning = {entry.death_id: entry for entry in base_game.ENTRIES}["drowning"]

    assert drowning.name_key_id == 0xB326A768
    assert drowning.category == menu_categories.ACCIDENTS
    assert drowning.native_interaction_id == 103463
    assert drowning.ages == {"CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER"}
    assert drowning.conditions == (death_catalog.SWIMMING, death_catalog.VAMPIRE_IN_OCEAN)
    assert drowning.variants == (death_catalog.DeathVariant(death_catalog.IN_OCEAN, 211504),)


def test_meteorite_entry_needs_the_outdoors() -> None:
    """When the entries are read, meteorite is an Accidents death running death_Meteorite for teens and older who are outdoors."""
    meteorite = {entry.death_id: entry for entry in base_game.ENTRIES}["meteorite"]

    assert meteorite.name_key_id == 0xA72AF23A
    assert meteorite.category == menu_categories.ACCIDENTS
    assert meteorite.native_interaction_id == 286935
    assert meteorite.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}
    assert meteorite.conditions == (death_catalog.OUTDOORS,)


def test_vending_machine_entry_needs_a_working_machine() -> None:
    """When the entries are read, the vending machine is an Accidents death for teens and older on an unbroken machine."""
    vending_machine = {entry.death_id: entry for entry in base_game.ENTRIES}["vending_machine"]

    assert vending_machine.name_key_id == 0x76CE5174
    assert vending_machine.category == menu_categories.ACCIDENTS
    assert vending_machine.native_interaction_id == 249705
    assert vending_machine.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}
    assert vending_machine.target == death_catalog.DeathTarget(
        frozenset({369615, 248484, 248485, 248487, 248488, 248489, 248490, 248491, 286962}), 0x810AD93D, frozenset({15076})
    )


def test_laughter_entry_matches_the_game_tuning() -> None:
    """When the entries are read, laughter is an Emotional death running death_Laughter for young adults and older."""
    laughter = {entry.death_id: entry for entry in base_game.ENTRIES}["laughter"]

    assert laughter.name_key_id == 0x7E661E9A
    assert laughter.category == menu_categories.EMOTIONAL
    assert laughter.native_interaction_id == 9297
    assert laughter.ages == {"YOUNGADULT", "ADULT", "ELDER"}


def test_anger_entry_matches_the_game_tuning() -> None:
    """When the entries are read, anger is an Emotional death running death_Anger for young adults and older."""
    anger = {entry.death_id: entry for entry in base_game.ENTRIES}["anger"]

    assert anger.name_key_id == 0x49D8DE5B
    assert anger.category == menu_categories.EMOTIONAL
    assert anger.native_interaction_id == 9252
    assert anger.ages == {"YOUNGADULT", "ADULT", "ELDER"}


def test_embarrassment_entry_matches_the_game_tuning() -> None:
    """When the entries are read, embarrassment is an Emotional death running death_Embarrassment for young adults and older."""
    embarrassment = {entry.death_id: entry for entry in base_game.ENTRIES}["embarrassment"]

    assert embarrassment.name_key_id == 0x3C717486
    assert embarrassment.category == menu_categories.EMOTIONAL
    assert embarrassment.native_interaction_id == 32314
    assert embarrassment.ages == {"YOUNGADULT", "ADULT", "ELDER"}


def test_hunger_entry_matches_the_game_tuning() -> None:
    """When the entries are read, hunger is a Natural death running death_Hunger for teens and older."""
    hunger = {entry.death_id: entry for entry in base_game.ENTRIES}["hunger"]

    assert hunger.name_key_id == 0x550F8E53
    assert hunger.category == menu_categories.NATURAL
    assert hunger.native_interaction_id == 13299
    assert hunger.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}


def test_old_age_entry_is_offered_to_elders_only() -> None:
    """When the entries are read, old age is a Natural death running death_OldAge for elders only."""
    old_age = {entry.death_id: entry for entry in base_game.ENTRIES}["old_age"]

    assert old_age.name_key_id == 0x23E184A2
    assert old_age.category == menu_categories.NATURAL
    assert old_age.native_interaction_id == 13300
    assert old_age.ages == {"ELDER"}


def test_elder_exhaustion_entry_is_offered_to_elders_only() -> None:
    """When the entries are read, elder exhaustion is a Natural death running death_ElderExhaustion for elders only."""
    elder_exhaustion = {entry.death_id: entry for entry in base_game.ENTRIES}["elder_exhaustion"]

    assert elder_exhaustion.name_key_id == 0x9EB7C44A
    assert elder_exhaustion.category == menu_categories.NATURAL
    assert elder_exhaustion.native_interaction_id == 9316
    assert elder_exhaustion.ages == {"ELDER"}


def test_every_base_game_death_is_blocked_by_pregnancy() -> None:
    """When the entries are read, pregnancy blocks every base game death."""
    assert all(entry.blocked_by_pregnancy for entry in base_game.ENTRIES)


def test_cowplant_entry_needs_a_hungry_plant_and_a_drained_sim() -> None:
    """When the entries are read, the cowplant is an Accidents death for teens and older that requires a hungry plant."""
    cowplant = {entry.death_id: entry for entry in base_game.ENTRIES}["cowplant"]

    assert cowplant.name_key_id == 0xDFA779B2
    assert cowplant.category == menu_categories.ACCIDENTS
    assert cowplant.native_interaction_id == 13298
    assert cowplant.ages == {"TEEN", "YOUNGADULT", "ADULT", "ELDER"}
    assert cowplant.conditions == (death_catalog.DRAINED,)
    assert cowplant.target == death_catalog.DeathTarget(
        frozenset({14847, 392332, 402638}),
        0x176CBFF1,
        is_required=True,
        required_state_id=15231,
        wrong_state_tooltip_key_id=0x88FFC5F1,
    )
