"""The pie menu categories of "Death...", identified by the tuning ids of DeathMenu.package."""

from typing import Dict, Tuple

# Plain strings instead of an enum, because the game's own `enum` module differs from the one the tests use.
ROOT = "root"
ACCIDENTS = "accidents"
EMOTIONAL = "emotional"
NATURAL = "natural"
PACK_SPECIFIC = "pack_specific"

# The categories inside Pack-specific, one per pack.
CITY_LIVING = "city_living"
SEASONS = "seasons"
ECO_LIFESTYLE = "eco_lifestyle"
SNOWY_ESCAPE = "snowy_escape"
COTTAGE_LIVING = "cottage_living"
FOR_RENT = "for_rent"
SPA_DAY = "spa_day"
JUNGLE_ADVENTURE = "jungle_adventure"
MY_FIRST_PET = "my_first_pet"
HIGH_SCHOOL_YEARS = "high_school_years"
LOVESTRUCK = "lovestruck"
GET_FAMOUS = "get_famous"
LIFE_AND_DEATH = "life_and_death"
ROYALTY_AND_LEGACY = "royalty_and_legacy"
STRANGERVILLE = "strangerville"
TINY_LIVING = "tiny_living"
VAMPIRES = "vampires"
REALM_OF_MAGIC = "realm_of_magic"
ENCHANTED_BY_NATURE = "enchanted_by_nature"
PACK_CATEGORIES: Tuple[str, ...] = (
    CITY_LIVING,
    SEASONS,
    ECO_LIFESTYLE,
    SNOWY_ESCAPE,
    COTTAGE_LIVING,
    FOR_RENT,
    SPA_DAY,
    JUNGLE_ADVENTURE,
    MY_FIRST_PET,
    HIGH_SCHOOL_YEARS,
    LOVESTRUCK,
    GET_FAMOUS,
    LIFE_AND_DEATH,
    ROYALTY_AND_LEGACY,
    STRANGERVILLE,
    TINY_LIVING,
    VAMPIRES,
    REALM_OF_MAGIC,
    ENCHANTED_BY_NATURE,
)

# FNV-1 64 of the lowercase tuning name with the high bit set, as for the other ids of the mod.
CATEGORY_IDS: Dict[str, int] = {
    ROOT: 0x89C08265A008D7B8,  # ts4m_DeathMenu_Category
    ACCIDENTS: 0x9665080DAA6D0397,  # ts4m_DeathMenu_Category_Accidents
    EMOTIONAL: 0x889FFF9BBCCF2165,  # ts4m_DeathMenu_Category_Emotional
    NATURAL: 0xC95FF0817EEED182,  # ts4m_DeathMenu_Category_Natural
    PACK_SPECIFIC: 0x91C0C950F5CE5AC8,  # ts4m_DeathMenu_Category_PackSpecific
    CITY_LIVING: 0xAC86C66DECF115C1,  # ts4m_DeathMenu_Category_CityLiving
    SEASONS: 0x8CB24C92DC969AFB,  # ts4m_DeathMenu_Category_Seasons
    ECO_LIFESTYLE: 0xCD715DB49D53920F,  # ts4m_DeathMenu_Category_EcoLifestyle
    SNOWY_ESCAPE: 0x933C537251944876,  # ts4m_DeathMenu_Category_SnowyEscape
    COTTAGE_LIVING: 0xCAD8C94D49E819D5,  # ts4m_DeathMenu_Category_CottageLiving
    FOR_RENT: 0xCE9189F718B16391,  # ts4m_DeathMenu_Category_ForRent
    SPA_DAY: 0xCD88AED462552E2F,  # ts4m_DeathMenu_Category_SpaDay
    JUNGLE_ADVENTURE: 0xC580187BC2143CF8,  # ts4m_DeathMenu_Category_JungleAdventure
    MY_FIRST_PET: 0xF72671C367352354,  # ts4m_DeathMenu_Category_MyFirstPet
    HIGH_SCHOOL_YEARS: 0xF7823FBBA2EFD293,  # ts4m_DeathMenu_Category_HighSchoolYears
    LOVESTRUCK: 0xC76050084F713533,  # ts4m_DeathMenu_Category_Lovestruck
    GET_FAMOUS: 0xFCAFAABBD056917E,  # ts4m_DeathMenu_Category_GetFamous
    LIFE_AND_DEATH: 0xEC504E769725BD9E,  # ts4m_DeathMenu_Category_LifeAndDeath
    ROYALTY_AND_LEGACY: 0xEDABA4FB2CC4EE8D,  # ts4m_DeathMenu_Category_RoyaltyAndLegacy
    STRANGERVILLE: 0x82241887E17174DB,  # ts4m_DeathMenu_Category_StrangerVille
    TINY_LIVING: 0xA633BAED1B4A460E,  # ts4m_DeathMenu_Category_TinyLiving
    VAMPIRES: 0x96BA8A53B84D09EE,  # ts4m_DeathMenu_Category_Vampires
    REALM_OF_MAGIC: 0xBFF755A07AB8A470,  # ts4m_DeathMenu_Category_RealmOfMagic
    ENCHANTED_BY_NATURE: 0xFA99307288B865E3,  # ts4m_DeathMenu_Category_EnchantedByNature
}
