---
name: platform-work-on-branch
description: Git discipline for data-platform work - create a feature branch from a fresh main, commit in small logical steps, keep secrets and local artifacts out, and open a PR with validation evidence. Use at the start and end of any pipeline/model build, or when the user says "work on a branch".
---

# Work on a branch

## Start

1. `git status` must be clean. If not, stop and ask, don't stash the user's work.
2. `git fetch origin && git switch main && git pull --ff-only`
3. Branch name: `feat/<source>-<short-goal>` (e.g. `feat/servicenow-incident-backlog`).
   `git switch -c <branch>`
4. Check `.gitignore` contains at least:
   ```
   .dlt/secrets.toml
   *.duckdb
   *.duckdb.wal
   _storage/
   target/
   dbt_packages/
   logs/
   .env
   ```
   Add missing lines in their own first commit.

## While working

- Commit after each stage that leaves the repo in a working state:
  `pipeline: add servicenow incident source`, `models: add fact_incident`,
  `contract: enforce contract on mart_portfolio`.
- Before every commit run `git diff --cached` and check for secrets: passwords,
  private keys, tokens, account URLs with credentials. If found, unstage and fix.
- Run the repo's own checks before committing if they exist
  (`pre-commit run --all-files`, `sqlfluff lint`, `dbt parse`, `pytest`).
- Never `git push --force`, `reset --hard`, or delete branches without the user asking.

## Finish

1. Rebase or merge latest `main` only if the user wants it; resolve conflicts with them.
2. Push: `git push -u origin <branch>` — ask first if the user hasn't said to push.
3. PR body (from the run records in `runs/` and the spec in `specs/`):
   - What: source, tables loaded, models, published marts and their contracts
   - Evidence: validation numbers (DuckDB and Snowflake), dbt test results, parity checks
   - Decisions and assumptions
   - Deploy steps / things a human must do (secrets, grants, Airflow variables)
   - Rollback: which objects to drop
