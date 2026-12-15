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

A project that uses the factory starts from the companion repo
**data-product-starter**: `factory.toml`, `tools/factory.py`, `tools/validate.py`,
the spec template and a sample product.

## What's inside

```
.claude-plugin/marketplace.json      marketplace "data-factory"
plugins/data-factory/
  .claude-plugin/plugin.json
  hooks/hooks.json                   PreToolUse guard on Bash/PowerShell and Write/Edit
  scripts/factory_guard.py           the guard (Python stdlib, runs on Windows and macOS)
  skills/<n>-<group>/<skill>/        station and capability skills, by group (see below)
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

| Group (folder) | Skills |
|---|---|
| specify (`skills/1-specify/`) | `spec-me`, `to-contract`, `to-checks` |
| discover (`skills/2-discover/`) | `steal-with-pride`, `scoping-sources`, `scoping-databases` |
| ingest (`skills/3-ingest/`) | `rest-api-pipeline`, `database-pipeline`, `file-pipeline`, `verified-source`, `to-landing`, `raw-check`, `table-takeover` |
| transform (`skills/4-transform/`) | `ontology`, `to-cdm`, `modelling`, `diagnosing-models`, `source-drift`, `impact-review` |
| serve (`skills/5-serve/`) | `publish`, `streamlit-app`, `semantic-view`, `ai-ready`, `cortex-agent` |
| analyse (`skills/6-analyse/`) | `ask-data`, `table-xray`, `dash-me` |
| platform (`skills/7-platform/`) | `ask-factory`, `run-station`, `branching`, `setup-credentials`, `scheduling`, `reconcile`, `cortex-handoff` |

**Depends on** (pinned in `plugin.json`): `mattpocock-skills@mattpocock` `^1.3.2` (grilling, domain-modeling, tdd, to-tickets), `data@knowledge-work-plugins` `^1.1.0` (analyze, explore-data) and Streamlit's `developing-with-streamlit` skill, which the starter's session-start hook links into `.claude/skills/` from its `streamlit` dev dependency. The specify, serve and analyse skills are thin wrappers: they call those skills and add only the factory's steps.

Snowflake-native scheduling (dynamic tables, dbt Projects on Snowflake) is out of
scope: Airflow schedules (D13). The semantic view, AI readiness, Cortex agent and
Cortex Code skills were shelved before, and their Snowflake SQL still needs checking
against the current docs.

The capability skills still need review against real repos. Check them on the
pilot before relying on them.

## Install

1. Push this repo to GitHub, for example as `<you>/data-factory`.
2. In a project, add the marketplaces and plugin for the whole team by committing
   `.claude/settings.json` (the starter repo already has it). The `mattpocock` and
   `knowledge-work-plugins` marketplaces hold the plugins data-factory depends on:
   ```json
   {
     "extraKnownMarketplaces": {
       "data-factory": { "source": { "source": "github", "repo": "<you>/data-factory" } },
       "mattpocock": { "source": { "source": "github", "repo": "mattpocock/skills" } },
       "knowledge-work-plugins": { "source": { "source": "github", "repo": "anthropics/knowledge-work-plugins" } }
     },
     "enabledPlugins": { "data-factory@data-factory": true }
   }
   ```
   Or for yourself only: `/plugin marketplace add` each of `<you>/data-factory`,
   `mattpocock/skills` and `anthropics/knowledge-work-plugins`, then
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
