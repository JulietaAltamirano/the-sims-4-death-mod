import death_menu


def test_mod_version_matches_current_release() -> None:
    assert death_menu.MOD_VERSION == "0.1.0"
