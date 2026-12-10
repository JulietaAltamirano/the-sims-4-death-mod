# Commit conventions

## Small commits
- Give each commit a single, narrow responsibility. Split changes that can be reviewed independently.
- Keep each commit short enough to review in one sitting.
- Each commit must leave the repository in a working state.

## Review before committing
- Never commit without the user's explicit authorization.
- Before each commit, show the files changed, a short summary, and the proposed message. Then wait for the user to review the code.
- Each authorization covers one commit only. Approving a plan does not authorize any commit.
- If the changes are modified after being authorized, ask again.

## Planning
- Divide every implementation plan into small steps, one commit each, with its proposed title and scope.
- Implement one step at a time, and get it reviewed and committed before starting the next one.
