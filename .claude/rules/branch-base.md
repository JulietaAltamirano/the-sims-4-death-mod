# Branch base

## Starting new branches
- Create every new branch from `master`, never from another feature branch.
- Branch from `origin/master`, not from a stale local `master`.
- Run `git fetch origin` first. If local `master` is not in sync with `origin/master`, check out `master` and run `git pull`
  before creating the branch.
- Do not stack branches. If a change depends on an unmerged branch, wait until that branch is merged into `master`.
