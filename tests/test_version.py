import death_menu


def test_mod_version_matches_current_release() -> None:
    """When the mod version is read, it matches the current release, 1.0.0."""
    assert death_menu.MOD_VERSION == "1.0.0"
