# data-factory plugin

This plugin runs data and analytics engineering work as stations with gates:

- The router skill `platform-start-value-stream` picks the value stream from your goal: new
  data product, change, incident, analysis or migration.
- `platform-run-station` runs each step through the project's `tools/factory.py`, so every run
  leaves a record.
- About twenty capability skills cover dlt, dbt, Snowflake and Airflow work.

A PreToolUse guard hook blocks:

- unsafe git operations
- secrets in commits and files
- hand-written run records
- gated commands, such as prod dbt runs, Snowflake loads and opening a PR, until the
  required stations have passed on the current working tree

The hooks need `uv` and `git` on `PATH`. See the repository README for installation,
and the data-product-starter repo for a project that uses it.
