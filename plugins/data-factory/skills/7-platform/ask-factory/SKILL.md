---
name: ask-factory
description: "Router for data work: pick the value stream from the person's goal, set up branches in the right repos, and walk the stations and human gates in order. Use at the start of any data engineering or analytics engineering task."
---

# Start a value stream

## 0. Know where you are

Read `## Platform → Repos` in CLAUDE.md: `repo_role` (ingestion or dbt),
`paired_repo` and `domain`. Every domain has **two repos**:

- **Ingestion and orchestration repo:** dlt pipelines, raw contracts
  (`specs/<source>/contract.toml`), and the Airflow DAGs for both ingestion and dbt.
- **dbt repo:** models, tests, model contracts on published marts, exposures.

A stream often needs a PR in each. **Ingestion merges first, dbt second.**

## 1. Pick the stream from the goal

| Stream | Trigger | Stations, in order (repo) |
|---|---|---|
| **New data product** | New question, new source | spec, contract, acceptance checks → gate: approve spec → discover → ingest-dev, validate-dev (ingestion) → DAG (ingestion) → transform-dev, check-sources, impact (dbt) → gate: numbers sign-off → publish (dbt) → PRs |
| **Change to a product** | New field, metric or rule | spec delta → [ingestion change if the source changes] → transform-dev, check-sources, impact (dbt) → gate: numbers sign-off → PR |
| **Consolidation** | Merge existing builds into one product (e.g. a fast-track v1) | inventory existing builds → spec v1 = same service as today → build → **reconcile** → gate: reconciliation sign-off → PRs |
| **Incident** | Failed run, wrong or stale number | reproduce → root cause → fix in the repo that owns the cause → the stations the fix touches → PR with the cause written down |
| **Ad hoc analysis** | Stakeholder question | clarify → `ask-data` (read-only role) → answer with the SQL shown → offer a spec if it should become a product |

If the goal fits two streams, ask one question to decide. Say which stream you
picked, and why, in one line.

## 2. Set up

- Call the Skill tool with `branching`, then branch from fresh main in each repo the
  stream touches: `feat/<product>-<goal>`,
  `fix/<product>-<symptom>`. Same branch name in both repos.
- Read each repo's `factory.toml` for its stations and gates.
- Open or create the spec under `specs/<product>/` in the repo that owns the
  first step.

## 3. Walk the stations

- Run each station by calling the Skill tool with `run-station`, so it leaves a record.
- Inside a station, call the Skill tool with the capability skill that fits. For the
  two marked *person*, tell the person to run `/data-factory:<name>` instead:
  - **spec:** `spec-me` (*person*), then `to-contract` and
    `to-checks`; `table-xray` when a source or mart needs profiling first
  - **ingestion:** `scoping-sources`, `scoping-databases`,
    `rest-api-pipeline`, `database-pipeline`, `file-pipeline`, `verified-source`,
    `setup-credentials`, `to-landing`, `raw-check`,
    `scheduling`
  - **dbt:** `ontology`, `to-cdm`, `modelling`,
    `diagnosing-models`, `source-drift`, `impact-review`
  - **either:** `steal-with-pride`, `reconcile`,
    `table-takeover`, `cortex-handoff`
  - **serve (dbt repo):** `publish`, `streamlit-app`
  - **serve (Snowflake):** `semantic-view`, then
    `ai-ready`, then `cortex-agent`
  - **analyse:** `ask-data` for the ad hoc stream; `dash-me` (*person*) once `publish` has run
- At a **human gate**, stop and show the evidence: numbers, checks, the impact
  report, the reconciliation. Record the approval with
  `factory.py record <gate> --status passed --note "<who>"` only after it's
  given.

## 4. Finish

- `factory.py check` for every station the PR gate needs, in each repo.
- Open the ingestion PR first. In the dbt PR, link the ingestion PR and paste the
  impact report.
- In each PR body: the stream, what changed, station results, gate approvals,
  and what a person must still do (vault secrets, grants, image tags in DAGs).

## Connections a stream may need

Fetching tickets needs the Jira (Atlassian) MCP server. Reading DAG runs and logs
needs an Airflow MCP server or read access to the Airflow API. Snowflake work uses
the roles in CLAUDE.md. If a connection is missing, say so and continue with what
the person can paste in.
