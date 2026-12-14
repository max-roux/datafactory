# Data factory

This repo is a Claude Code plugin marketplace for running data and analytics
engineering work as a **factory**:

- **Value streams are the production lines**: new data product, change to a product,
  incident, ad hoc analysis, migration.
- **Stations are the steps on a line.** Each one is a skill, a script or a human
  approval, and hands one clear output to the next.
- **The control system runs on every line.** Hooks block unsafe actions, and run
  records prove which checks passed on which code.
- **Metrics come from the run records:** pass rate, first-time pass rate (how much
  rework), and lead time per branch.

The pattern for a project that uses the factory is in the companion repo
**data-product-starter**.

## What's inside

```
.claude-plugin/marketplace.json      marketplace "data-factory"
plugins/data-factory/
  .claude-plugin/plugin.json
  hooks/hooks.json                   PreToolUse guard on Bash/PowerShell and Write/Edit
  scripts/factory_guard.py           the guard (Python stdlib, runs on Windows and macOS)
  skills/                            station and capability skills (see below)
docs/blueprint.md                    the factory model: streams, stations, gates, metrics
docs/standards/run-record.schema.json
tests/test_guard.py                  17 tests against real temporary git repos
```

## What the guard enforces

| Rule | Blocks |
|---|---|
| Git safety | push to main or master, force push, `reset --hard`, `clean -f`, `branch -D` |
| Secrets | a commit whose staged diff contains a secret or a secrets file; a Write or Edit that puts a secret in a file; shell redirects into `.env` or `.dlt/secrets.toml` |
| Records | hand-written files under `runs/`: only `tools/factory.py` writes them |
| Station gates | any command matching a gate in the project's `factory.toml` (for example `dbt build --target prod`, `DLT_DESTINATION=snowflake`, `gh pr create`) unless the required stations passed on the **current** working tree |

The guard denies the call and tells Claude what to run instead. It allows everything
else and leaves the normal permission flow in charge.

## Skills

Every project declares its platform facts (environments, roles, Airflow version,
dbt conventions, prod manifest location) in its own `CLAUDE.md`. The template is
in `docs/standards/platform-facts.md`. The skills read those facts and never
hard-code organisation-specific values.

Each domain has **two repos**: an ingestion and orchestration repo (dlt, raw
contracts, Airflow DAGs) and a dbt repo (models, contracts on published marts).

| Layer | Skills |
|---|---|
| **Router** | `start-value-stream`: picks the stream (new product, change, consolidation, incident, analysis), works out which repo each step runs in, walks the steps and approvals |
| **Stations** | `run-station`: runs a step through the factory; reproduces and finds the root cause on failure |
| **Git** | `work-on-branch` |
| **Discover** | `collect-snowflake-context` (read-only role, no classified schemas), `find-source`, `find-sql-database-source` |
| **Ingest** (ingestion repo) | `create-rest-api-pipeline`, `create-sql-database-pipeline`, `create-filesystem-pipeline`, `create-and-update-verified-source`, `setup-secrets` (SSO and key-pair, no passwords), `setup-snowflake-destination` (personal dev schemas, frozen prod columns), `validate-data`, `migrate-existing-tables` |
| **Model** (dbt repo) | `create-ontology`, `generate-cdm`, `create-transformation` (Snowflake dev, slim CI, contracts, exposures), `debug-transformation` (Snowflake causes) |
| **Protect** (dbt repo) | `check-sources-against-raw`, `impact-analysis` |
| **Consolidate** | `reconcile-builds`: proves a v1 matches the builds it replaces |
| **Operate** (ingestion repo) | `schedule-in-airflow`: ingestion DAG → Dataset → dbt DAG, as Kubernetes pods |

Shelved for later (not loaded): semantic views, Cortex agents, AI readiness,
Cortex Code delegation, dynamic tables and dbt Projects on Snowflake. See
`shelved/README.md`.

The capability skills still need review against real repos. Check them on the
pilot before relying on them.

## Install

1. Push this repo to GitHub, for example as `<you>/data-factory`.
2. In a project, add the marketplace and plugin for the whole team by committing
   `.claude/settings.json` (the starter repo already has it):
   ```json
   {
     "extraKnownMarketplaces": { "data-factory": { "source": { "source": "github", "repo": "<you>/data-factory" } } },
     "enabledPlugins": { "data-factory@data-factory": true }
   }
   ```
   Or for yourself only: `/plugin marketplace add <you>/data-factory`, then
   `/plugin install data-factory@data-factory`.
3. Check the plugin with `claude plugin validate ./plugins/data-factory`.

**Requirements:** `uv` and `git` on `PATH`. The hooks run
`uv run --no-project python …`, so the same command works on Windows and macOS, and
nothing needs a binary download. If a Python package can't be installed from your
mirror, the guard still works: it only uses the standard library (Python 3.11+).

## Develop

```bash
uv run --with pytest pytest -q tests
```
