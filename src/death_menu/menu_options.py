"""The options of the "Death..." menu, which for now are test options that only write to the log."""

from typing import NamedTuple, Optional, Tuple

from death_menu import menu_categories


# Class responsibility: Describe one option of the menu: the key of its name, its category and the native death it runs, if any.
class MenuOption(NamedTuple):
    option_id: str
    name_key_id: int
    category: str
    # Tuning id of the game's death interaction; None in an option that only writes to the log.
    native_interaction_id: Optional[int] = None


# Temporary: the death catalog of TS4M-22 replaces these options. Each key is in package/strings/en-us.json.
MENU_OPTIONS: Tuple[MenuOption, ...] = (
    MenuOption("accidents_test_1", 0x188931FD, menu_categories.ACCIDENTS),  # DeathMenu_Option_AccidentsTest1: "Test accident 1"
    MenuOption("accidents_test_2", 0xFE0BB4B8, menu_categories.ACCIDENTS),  # DeathMenu_Option_AccidentsTest2: "Test accident 2"
    MenuOption("natural_test", 0x5D3FB3B5, menu_categories.NATURAL),  # DeathMenu_Option_NaturalTest: "Test natural death"
    MenuOption("test_pack_test", 0xCD589751, menu_categories.TEST_PACK),  # DeathMenu_Option_TestPackTest: "Test pack death"
)
