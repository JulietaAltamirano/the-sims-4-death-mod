"""The deaths of the base game."""

from typing import Tuple

from death_menu import death_catalog
from death_menu import menu_categories
from death_menu.death_catalog import DeathEntry, DeathTarget, DeathVariant


ENTRIES: Tuple[DeathEntry, ...] = (
    DeathEntry(
        death_id="fire",
        name_key_id=0xA089CDF2,  # DeathMenu_Death_Fire: "Fire"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=77372,  # death_Fire
        # From the `sim_info` test in the test_globals of death_Fire, in the tuning of build 1.130.87.1020: babies, infants and
        # toddlers cannot die by fire.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
    ),
    DeathEntry(
        death_id="electrocution",
        name_key_id=0x4568B340,  # DeathMenu_Death_Electrocution: "Electrocution"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=8650,  # death_Electrocution
        # From the `sim_info` test in the test_globals of death_Electrocution, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # death_Electrocution is refused in the jungle region of GP06, where the game uses death_Electrocution_Jungle instead.
        variants=(DeathVariant(death_catalog.IN_JUNGLE, 182673),),
    ),
    DeathEntry(
        death_id="drowning",
        name_key_id=0xB326A768,  # DeathMenu_Death_Drowning: "Drowning"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=103463,  # death_Drown
        # From the `sim_info` test in the test_globals of death_Drown, in the tuning of build 1.130.87.1020.
        ages=frozenset(("CHILD", "TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The tests of the death refuse mermaids.
        excluded_occults=frozenset((death_catalog.MERMAID,)),
        # death_Drown requires the Sim to be swimming in a pool, and Death_Drowning_Ocean in the ocean.
        # Vampires can only drown in the ocean.
        conditions=(death_catalog.SWIMMING, death_catalog.VAMPIRE_IN_OCEAN),
        variants=(DeathVariant(death_catalog.IN_OCEAN, 211504),),
    ),
    DeathEntry(
        death_id="meteorite",
        name_key_id=0xA72AF23A,  # DeathMenu_Death_Meteorite: "Meteorite"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=286935,  # death_Meteorite
        # From the `sim_info` test in the test_globals of death_Meteorite, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # death_Meteorite requires the Sim to be outdoors.
        conditions=(death_catalog.OUTDOORS,),
    ),
    DeathEntry(
        death_id="vending_machine",
        name_key_id=0x76CE5174,  # DeathMenu_Death_VendingMachine: "Vending machine"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=249705,  # death_VendingMachine
        # From the `sim_info` test in the test_globals of death_VendingMachine, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        target=DeathTarget(
            # Every vending machine that death_VendingMachine can run on, in the same tuning.
            object_ids=frozenset((369615, 248484, 248485, 248487, 248488, 248489, 248490, 248491, 286962)),
            missing_tooltip_key_id=0x810AD93D,  # DeathMenu_Tooltip_VendingMachine
            unusable_state_ids=frozenset((15076,)),  # Broken
        ),
    ),
    DeathEntry(
        death_id="laughter",
        name_key_id=0x7E661E9A,  # DeathMenu_Death_Laughter: "Laughter"
        category=menu_categories.EMOTIONAL,
        native_interaction_id=9297,  # death_Laughter
        # From the `sim_info` test in the test_globals of death_Laughter, in the tuning of build 1.130.87.1020.
        ages=frozenset(("YOUNGADULT", "ADULT", "ELDER")),
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        conditions=(
            death_catalog.NO_MUNDANE_CALLING,
            death_catalog.NO_CRINGE,
            death_catalog.NO_SHADY,
            death_catalog.NO_SHOCKED_GIGGLES,
        ),
    ),
    DeathEntry(
        death_id="anger",
        name_key_id=0x49D8DE5B,  # DeathMenu_Death_Anger: "Anger"
        category=menu_categories.EMOTIONAL,
        native_interaction_id=9252,  # death_Anger
        # From the `sim_info` test in the test_globals of death_Anger, in the tuning of build 1.130.87.1020.
        ages=frozenset(("YOUNGADULT", "ADULT", "ELDER")),
        excluded_occults=frozenset((death_catalog.VAMPIRE, death_catalog.WEREWOLF)),
        conditions=(death_catalog.NO_MUNDANE_CALLING, death_catalog.NO_WEREBIES, death_catalog.NO_ANGER_BOMB),
    ),
    DeathEntry(
        death_id="embarrassment",
        name_key_id=0x3C717486,  # DeathMenu_Death_Embarrassment: "Embarrassment"
        category=menu_categories.EMOTIONAL,
        native_interaction_id=32314,  # death_Embarrassment
        # From the `sim_info` test in the test_globals of death_Embarrassment, in the tuning of build 1.130.87.1020.
        ages=frozenset(("YOUNGADULT", "ADULT", "ELDER")),
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
        conditions=(death_catalog.NO_MUNDANE_CALLING,),
    ),
    DeathEntry(
        death_id="hunger",
        name_key_id=0x550F8E53,  # DeathMenu_Death_Hunger: "Hunger"
        category=menu_categories.NATURAL,
        native_interaction_id=13299,  # death_Hunger
        # From the `sim_info` test in the test_globals of death_Hunger, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        # The death accepts them, but what causes it never happens to them.
        excluded_occults=frozenset((death_catalog.VAMPIRE, death_catalog.FAIRY)),
        # death_Hunger is refused while swimming or on a water scooter.
        conditions=(death_catalog.NOT_SWIMMING,),
    ),
    DeathEntry(
        death_id="old_age",
        name_key_id=0x23E184A2,  # DeathMenu_Death_OldAge: "Old age"
        category=menu_categories.NATURAL,
        native_interaction_id=13300,  # death_OldAge
        # Narrower than the tuning, which allows teens and older: the game only pushes this death on elders.
        ages=frozenset(("ELDER",)),
        excluded_occults=frozenset((death_catalog.VAMPIRE, death_catalog.POTION_OF_IMMORTALITY)),
    ),
    DeathEntry(
        death_id="elder_exhaustion",
        name_key_id=0x9EB7C44A,  # DeathMenu_Death_ElderExhaustion: "Elder exhaustion"
        category=menu_categories.NATURAL,
        native_interaction_id=9316,  # death_ElderExhaustion
        # Narrower than the tuning, which allows teens and older: the game names this death for elders.
        ages=frozenset(("ELDER",)),
        excluded_occults=frozenset((death_catalog.VAMPIRE,)),
    ),
    DeathEntry(
        death_id="cowplant",
        name_key_id=0xDFA779B2,  # DeathMenu_Death_Cowplant: "Cowplant"
        category=menu_categories.ACCIDENTS,
        native_interaction_id=13298,  # death_Cowplant
        # From the `sim_info` test in the test_globals of death_Cowplant, in the tuning of build 1.130.87.1020.
        ages=frozenset(("TEEN", "YOUNGADULT", "ADULT", "ELDER")),
        conditions=(death_catalog.DRAINED,),
        target=DeathTarget(
            # object_Cowplant and the two of EP17 that have death_Cowplant, in the same tuning.
            object_ids=frozenset((14847, 392332, 402638)),
            missing_tooltip_key_id=0x176CBFF1,  # DeathMenu_Tooltip_CowplantMissing
            # The game refuses the death without the plant.
            is_required=True,
            required_state_id=15231,  # Hunger_3_Hungry
            wrong_state_tooltip_key_id=0x88FFC5F1,  # DeathMenu_Tooltip_CowplantNotHungry
        ),
    ),
)
