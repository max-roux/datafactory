---
name: start-value-stream
description: Router for data work. Picks the right value stream (new data product, change to a product, incident, ad hoc analysis, migration) from the person's goal, sets up the branch, and walks the stream's stations and human gates in order. Use at the start of any data engineering or analytics engineering task.
---

# Start a value stream

## 1. Pick the stream from the goal

| Stream | Typical trigger | Stations, in order |
|---|---|---|
| **New data product** | new question or new source | spec → gate: approve spec → discover → ingest-dev → validate-dev → transform-dev → serve → gate: numbers sign-off → PR |
| **Change to a product** | new field, metric or rule | spec delta → transform-dev (+ ingest-dev if the source changes) → validate-dev → gate: numbers sign-off → PR |
| **Incident** | failed run, wrong or stale number | reproduce → root cause → fix → the stations the fix touches → PR with the cause written down |
| **Ad hoc analysis** | stakeholder question | clarify question → query → answer with the SQL shown → offer a spec if it should become a product |
| **Migration** | tool or platform change | inventory → parallel run → reconcile → gate: cutover approval |

If the goal fits two streams, ask one question to decide. Say which stream you picked
and why in one line.

## 2. Set up

- Branch from a fresh main: `feat/<product>-<goal>`, `fix/<product>-<symptom>` for incidents.
  Never commit to main.
- Read `factory.toml` to see which stations and gates this project defines.
- Open or create the spec under `specs/<product>/` (the spec is the source of truth for
  tests and acceptance).

## 3. Walk the stations

- Run each station with the `run-station` skill so it leaves a record.
- At a **human gate**, stop, show the evidence (numbers, checks, diff) and ask. Record the
  approval with `factory.py record <gate> --status passed --note "<who>"` only after it is given.
- Use the capability skills for the work inside a station: `find-source`,
  `create-rest-api-pipeline`, `create-sql-database-pipeline`, `create-filesystem-pipeline`,
  `setup-secrets`, `validate-data`, `create-transformation`, `debug-transformation`,
  `create-snowflake-semantic-view`, `schedule-in-airflow` and the others in this plugin.

## 4. Finish

- Run `factory.py check` for every station the PR gate needs, then open the PR.
- PR body: stream, what changed, station results (from the records), gate approvals,
  and anything a person must still do (secrets, grants, Airflow variables).

## Connections a stream may need

Fetching a ticket needs the Jira (Atlassian) MCP server; reading DAG runs and logs needs an
Airflow MCP server or read access to the Airflow API; Snowflake work needs a dev schema and a
read-only role for discovery. If one is missing, say so and continue with what the person can
paste in.
