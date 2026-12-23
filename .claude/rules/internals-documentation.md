# Internals documentation

## What goes in `docs/internals.md` and `docs/internals/`
- Write only verified facts about the game: its code, formats and behavior.
- Do not write anything about this mod there: not its names, menus, categories, options, ids, files, decisions or test results.
- Phrase each fact in general terms, so it would be true for any mod. For example, write "a category with no menu item is not shown",
  not "Emotional is hidden".
- State the build where each fact was verified, and whether it was confirmed in-game or read from the code.

## Where mod information goes instead
- How the mod works and how to use it: `README.md`.
- What changed in each version: `CHANGELOG.md`.
- Results of the mod's in-game checks: the pull request.
- Design decisions: the reports in `notes/`.
