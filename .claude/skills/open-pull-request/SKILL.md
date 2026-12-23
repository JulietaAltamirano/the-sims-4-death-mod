---
name: open-pull-request
description: >-
  Use when invoked as `/open-pull-request` or when the user asks to open, create or make a pull
  request ("abrí una PR", "crea la PR"). Opens it against master with a title and description,
  assigns it to the user, and adds the `release` label when it publishes a release and the
  `ai configuration` label when it adds or changes Claude skills or rules.
---

# Open Pull Request

Use this skill when the user asks to open a pull request for the current branch.

## Prepare

1. Read the current branch with `git branch --show-current`. If it is `master`, stop and tell the user.
2. Make sure the worktree is clean (`git status`). If there are uncommitted changes, tell the user
   and stop; do not commit on their behalf (see the commit rules).
3. Run `git fetch origin`, then review what the PR contains with
   `git log origin/master..HEAD --oneline` and `git diff origin/master...HEAD --stat`.
   If there are no commits ahead of `origin/master`, stop and tell the user.
4. Check whether the branch already has an open PR with `gh pr view`. If it does, report its URL
   instead of opening another one.

## Title

1. Use the same key rule as the `write-commit` skill: the Jira key at the start of the branch name
   (`^[A-Z][A-Z0-9]*-[0-9]+`), or the literal `POC` for `POC-` branches. If neither applies, ask the
   user for the key; do not guess.
2. Format: `<key> - <title>`, in English, within 100 characters. For a release, use the form
   `TS4M-22 - Release 0.4.0`.

## Description

1. Write it in English, short and specific: what the PR changes and why, in one or two paragraphs
   or a few bullets. Base it on the commits and the diff, not on assumptions.
2. Put the results of the mod's in-game checks and the test results here, as the project rules
   require (for example, "136 tests pass on Python 3.7"). Only report checks that were actually run;
   never invent results.
3. For a release PR, also add the post-merge step, for example: "After merging, tag the merge
   commit `v0.4.0`."
4. End with the attribution line:

   ```text
   🤖 Generated with [Claude Code](https://claude.com/claude-code)
   ```

## Labels

### Release

Treat the PR as a release when at least one of these is true:

- the branch name or the commit titles contain `release`;
- the diff sets the mod version or dates a version entry in `CHANGELOG.md`.

If it is ambiguous, ask the user. When it is a release, add the `release` label (it already exists
in the repository).

### AI configuration

When the diff adds or modifies files under `.claude/skills/` or `.claude/rules/`, add the
`ai configuration` label (it already exists in the repository). A PR can carry both labels.

## Open it

1. The branch must be pushed. If it has no upstream, push it with `git push -u origin <branch>`;
   the request to open the PR already authorizes this push.
2. Do not ask for approval of the title, description or label: the request to open the PR is the
   authorization, so decide them using the rules above and create the PR directly. Ask only when
   something cannot be decided (a missing Jira key, an ambiguous release).
3. Create it with a body file to preserve formatting:

   ```bash
   gh pr create --base master --head <branch> --title "<title>" --body-file <file> \
     --assignee @me [--label release] [--label "ai configuration"]
   ```

   Write the body file in the scratchpad directory, not in the repository. `--assignee @me` assigns
   the PR to the authenticated GitHub user (the user themselves).
4. Never merge the PR.
5. Verify with `gh pr view --json url,title,assignees,labels` and report the URL, the assignee and
   the labels.
