import json
from collections import Counter
from pathlib import Path
from typing import Dict

from death_menu import menu_categories
from death_menu import menu_options


STRINGS = Path(__file__).resolve().parents[1] / "package" / "strings" / "en-us.json"


def read_english_texts() -> Dict[int, str]:
    """Return the English texts of the string table by their key."""
    return {int(key, 0): text for key, text in json.loads(STRINGS.read_text(encoding="utf-8")).items()}


def test_option_ids_and_name_keys_are_unique() -> None:
    """When the options are listed, no two share an id or a name key."""
    options = menu_options.MENU_OPTIONS

    assert len({option.option_id for option in options}) == len(options)
    assert len({option.name_key_id for option in options}) == len(options)


def test_every_option_is_shown_by_a_category_with_a_tuning_id() -> None:
    """When the options are listed, each one belongs to a category that has a tuning id."""
    assert {option.category for option in menu_options.MENU_OPTIONS} <= set(menu_categories.CATEGORY_IDS)


def test_options_hold_only_the_key_of_their_name() -> None:
    """When the options are read, their names are string table keys and no text, and each key has a non-empty English text."""
    texts = read_english_texts()

    for option in menu_options.MENU_OPTIONS:
        assert isinstance(option.name_key_id, int)
        assert texts[option.name_key_id].strip()


def test_test_options_cover_every_menu_case() -> None:
    """When the options per category are counted, accidents, natural and test pack have one each and the others none."""
    counts = Counter(option.category for option in menu_options.MENU_OPTIONS)

    assert counts == {menu_categories.ACCIDENTS: 1, menu_categories.NATURAL: 1, menu_categories.TEST_PACK: 1}
    assert menu_categories.EMOTIONAL not in counts and menu_categories.SUPERNATURAL not in counts


def test_fire_is_the_only_native_death() -> None:
    """When the options with a native death are listed, there is only Fire, in Accidents, running the game's death by fire."""
    native = [option for option in menu_options.MENU_OPTIONS if option.native_interaction_id is not None]

    assert [(option.option_id, option.category, option.native_interaction_id) for option in native] == [
        ("fire", menu_categories.ACCIDENTS, 77372)
    ]
    assert read_english_texts()[native[0].name_key_id] == "Fire"
