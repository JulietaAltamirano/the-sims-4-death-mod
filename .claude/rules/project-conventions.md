# Project conventions

## Language
- Write all project-authored content in English: code, comments, documentation, commit messages, and user-facing text.

## Naming
- `snake_case`: functions, methods, variables, parameters, properties (following PEP 8).
- `PascalCase`: classes, interfaces, types, enums, and components.
- `UPPER_SNAKE_CASE`: constants.
- Use `kebab-case` for file names, except for Python files (`snake_case`, following PEP 8) or when a framework requires another format.
- Name branches `[key]-kebab-case-description`, with the Jira key in uppercase (for example, `TS4M-2-add-death-hook`).
  Use `POC-` followed by a kebab-case description for branches without a ticket.
  Keep branch names at 50 characters or fewer.
- Use descriptive names. Avoid abbreviations and single-letter names, except for short loop indices.

## Code quality
- Limit source-code lines to 140 characters; wrap longer lines without reducing readability.
- Keep files under 300 lines. If one grows past that, split it by responsibility.
- Keep functions under 40 lines and focused on a single task.
- Prefer clear, readable code over clever code. Avoid unnecessary complexity and premature abstractions.
- Follow the established best practices of the language and frameworks in use.
- In Python, add type hints to all parameters and return values, using syntax compatible with Python 3.7.
- Comments explain why, not what.
- Every class must have a comment beginning with `Class responsibility` that briefly describes its responsibility.
- Every function and method must have a docstring that briefly describes what it does. Test functions follow the next rule instead.
- Every test function must have a docstring written as a test case: the scenario being tested and the expected result.
- Leave one blank line at the end of every file.

## Python compatibility requirements
- The Sims 4 currently uses Python 3.7.
- Write all in-game scripts using syntax compatible with Python 3.7.
- Use Python 3.7.x to compile scripts.
- Do not use Python 3.8+ syntax or standard-library features.
- Compile all source files into Python 3.7-compatible `.pyc` files and package them inside the `.ts4script` archive.
- Do not rely on the game compiling raw `.py` files.
- Verify the Python bytecode magic number before packaging.
- The development IDE may use a newer Python version, but in-game scripts must remain compatible with Python 3.7.

## Exceptions
- Preserve names and formats required by a language, framework, or external API.
- Preserve existing project interfaces even when their names or formats differ from these conventions.
- When editing existing code, match the surrounding style instead of reformatting unrelated parts.
