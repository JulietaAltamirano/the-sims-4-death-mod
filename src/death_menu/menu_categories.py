"""The pie menu categories of "Death...", identified by the tuning ids of DeathMenu.package."""

from typing import Dict

# Plain strings instead of an enum, because the game's own `enum` module differs from the one the tests use.
ROOT = "root"
ACCIDENTS = "accidents"
EMOTIONAL = "emotional"
NATURAL = "natural"
SUPERNATURAL = "supernatural"
PACK_SPECIFIC = "pack_specific"
# Temporary: stands for the category that each pack will get, to check that three menu levels render.
TEST_PACK = "test_pack"

# FNV-1 64 of the lowercase tuning name with the high bit set, as for the other ids of the mod.
CATEGORY_IDS: Dict[str, int] = {
    ROOT: 0x89C08265A008D7B8,  # ts4m_DeathMenu_Category
    ACCIDENTS: 0x9665080DAA6D0397,  # ts4m_DeathMenu_Category_Accidents
    EMOTIONAL: 0x889FFF9BBCCF2165,  # ts4m_DeathMenu_Category_Emotional
    NATURAL: 0xC95FF0817EEED182,  # ts4m_DeathMenu_Category_Natural
    SUPERNATURAL: 0xCD5BBE5F5F90C5E7,  # ts4m_DeathMenu_Category_Supernatural
    PACK_SPECIFIC: 0x91C0C950F5CE5AC8,  # ts4m_DeathMenu_Category_PackSpecific
    TEST_PACK: 0xD65CB30F95117170,  # ts4m_DeathMenu_Category_TestPack
}
