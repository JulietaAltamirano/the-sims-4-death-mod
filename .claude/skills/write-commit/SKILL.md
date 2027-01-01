---
name: write-commit
description: >-
  Use when invoked as `/write-commit` or when the user asks to create, make or write a
  commit, including "commitea". Do not use for questions about
  existing commits. Create it with the branch-based key and required message format.
---

# Write Commit

Use this skill when the user asks to create or write a Git commit.

## Determine the commit key

1. Read the current branch with `git branch --show-current`.
2. If the branch name starts with `POC-`, use the literal `POC` as the commit key
   instead of a Jira issue key.
3. Treat the key as the initial uppercase project key and numeric issue ID
   (`^[A-Z][A-Z0-9]*-[0-9]+`), followed by `-` or the end of the branch name.
   Branches follow `[key]-kebab-case-description`; for example,
   `SD-2-add-death-hook` has the key `SD-2`. Apply this rule only when the branch does not start with `POC-`.
4. If the branch name does not start with `POC-` and has no valid Jira key in
   that position, do not guess. Ask the user for the Jira key before creating
   the commit.

## Check the author email

Commits use the GitHub `noreply` address of the user, so that their personal email is not published:
`119724741+JulietaAltamirano@users.noreply.github.com`.

Before committing, run `git config user.email`. If it returns another address, set the `noreply` one for this
repository only, with `git config --local user.email <address>`. Do not change the global configuration or the
signing key: the commits stay signed.

## Prepare and create the commit

1. Inspect the worktree and staged changes. Review the diff to understand what
   the commit contains.
2. Keep the commit small, with a single responsibility. If the changes cover more
   than one, propose how to split them and handle one commit at a time.
3. Stage only changes that belong to this commit. Do not include unrelated or
   sensitive files, and do not discard the user's changes. If the staged files
   include unrelated changes, ask the user before committing.
4. Write the title and description in English. Use a concise summary of the
   changes for the title, keeping the whole first line (key included) within 100
   characters, and a brief description that adds useful detail and
   contains no more than 25 words.
5. Write the message with this exact structure:

   ```text
   <commit key> - <commit title>

   <description of up to 25 words>
   ```

   Example:

   ```text
   SD-2 - Add death notifications

   Notify players when a Sim dies and include the cause of death in the message.
   ```

6. Keep any required commit trailers after the description; trailers are not
   part of the 25-word description limit.
7. Before committing, show the user the files included, a short summary of the
   changes, and the proposed message. Then stop and wait for them to review the
   code. A request to commit starts this review; it does not replace the
   authorization.
8. Create the commit only after the user explicitly authorizes it. If the changes
   are modified after that, ask again.
9. Do not amend or rewrite existing commits unless the user explicitly asks.
10. After committing, verify the new commit and report its hash and message.
11. Do not push unless the user explicitly asks.
