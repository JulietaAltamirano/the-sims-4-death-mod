from types import ModuleType, SimpleNamespace
from typing import List

import pytest
import services
import sims4.resources

from death_menu import death_catalog
from death_menu import localization
from death_menu import menu_categories
from interaction_fakes import make_entry, make_interaction, make_sim


def test_one_menu_item_is_offered_per_entry_the_age_allows(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When an adult's potential interactions are requested, there is one pair per adult entry, each carrying its entry."""
    adult_entries = (make_entry("fire"), make_entry("drowning", 456, ("CHILD", "ADULT")))
    child_entry = make_entry("child_only", 789, ("CHILD",))
    monkeypatch.setattr(death_catalog, "_active_catalog", (adult_entries[0], child_entry, adult_entries[1]))
    interaction_class = death_interaction.DeathMenuInteraction
    sim = make_sim(age_name="ADULT")

    pairs = list(interaction_class.potential_interactions(sim, "context", extra="value"))

    assert pairs == [death_interaction.AffordanceObjectPair.return_value] * 2
    calls = death_interaction.AffordanceObjectPair.call_args_list
    assert [call[1]["entry"] for call in calls] == list(adult_entries)
    assert all(call[0] == (interaction_class, sim, interaction_class, None) for call in calls)
    assert all(call[1]["extra"] == "value" for call in calls)


def test_no_menu_item_is_offered_to_a_sim_that_pregnancy_blocks(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When pregnancy blocks deaths on an adult Sim, no menu item is offered for entries it blocks."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(),))
    monkeypatch.setattr(death_interaction.pregnancy_restrictions, "pregnancy_blocks_death", lambda _: True)

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(), "context")) == []


def test_no_menu_item_is_offered_to_a_servo(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the Sim is a servo, no menu item is offered, so "Death..." is not shown."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(),))
    monkeypatch.setattr(death_interaction.occult_compatibility, "occults_of", lambda _: frozenset({death_catalog.SERVO}))

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(), "context")) == []


def test_no_menu_item_is_offered_to_a_toddler(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When no entry allows the toddler age, a toddler is offered no menu item, so "Death..." is not shown."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(ages=("CHILD", "ADULT")),))

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(age_name="TODDLER"), "context")) == []


def test_unreadable_age_offers_no_menu_item_and_is_logged(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch, messages: List[str]
) -> None:
    """When the target's age cannot be read, no menu item is offered and the error is logged."""
    monkeypatch.setattr(death_catalog, "_active_catalog", (make_entry(),))
    sim_without_age = SimpleNamespace(sim_info=SimpleNamespace())

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(sim_without_age, "context")) == []
    assert "AttributeError" in messages[0]


def test_no_menu_item_is_offered_before_the_catalog_is_loaded(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the catalog has not been loaded, no menu item is offered."""
    monkeypatch.setattr(death_catalog, "_active_catalog", ())

    assert list(death_interaction.DeathMenuInteraction.potential_interactions(make_sim(), "context")) == []


def test_name_is_the_localized_text_of_the_entry(death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the name is requested from the class or from an item, it is the localized string of the entry's name key."""
    entry = make_entry()
    monkeypatch.setattr(localization, "localized_string", lambda key: "localized {:#x}".format(key))
    interaction = make_interaction(death_interaction, entry)

    from_parameters = death_interaction.DeathMenuInteraction._get_name(entry=entry)

    assert from_parameters == interaction._get_name() == "localized {:#x}".format(entry.name_key_id)


def test_category_is_the_loaded_tuning_of_the_entry_category(
    death_interaction: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When the category is requested from the class or from an item, it is the loaded tuning of the entry's category."""
    entry = make_entry()
    category_tuning = object()
    category_id = menu_categories.CATEGORY_IDS[entry.category]
    manager = SimpleNamespace(types={("category", category_id): category_tuning, ("category", 1): object()})
    monkeypatch.setattr(services, "get_instance_manager", lambda manager_type: manager)
    monkeypatch.setattr(sims4.resources, "get_resource_key", lambda instance_id, manager_type: ("category", instance_id))
    interaction = make_interaction(death_interaction, entry)

    from_parameters = death_interaction.DeathMenuInteraction.get_pie_menu_category(entry=entry)

    assert from_parameters is interaction.get_pie_menu_category() is category_tuning
