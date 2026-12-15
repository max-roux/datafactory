---
name: dbt-projects-on-snowflake
description: Deploy and run the dbt gold layer as a dbt Project object inside Snowflake (snow dbt deploy / EXECUTE DBT PROJECT), including profile requirements and scheduling with a Snowflake task. Use when the user wants dbt to run natively in Snowflake instead of from Airflow or a laptop.
---

# dbt Projects on Snowflake

Check the current Snowflake docs before running — command flags change.

## Prerequisites

- Snowflake CLI (`snow`) with a connection for a role that can create dbt projects in the target schema
- `profiles.yml` inside the project folder with a Snowflake target; **no password**
  (the project runs as the calling user/role inside Snowflake)
- Packages: either commit `dbt_packages/` or allow an external access integration for `dbt deps`

## Deploy

```bash
snow dbt deploy <project_name> --source . --database ANALYTICS --schema DBT_PROJECTS -c <conn>
```

## Run

```sql
EXECUTE DBT PROJECT ANALYTICS.DBT_PROJECTS.<project_name>
  ARGS = 'build --target prod --select marts.incident_backlog';
```
Read the run output; on failure use `transform-debug-transformation` locally and redeploy.

## Schedule (optional)

```sql
CREATE OR REPLACE TASK ANALYTICS.DBT_PROJECTS.RUN_INCIDENT_BACKLOG
  WAREHOUSE = WH_TRANSFORM
  SCHEDULE = 'USING CRON 0 * * * * UTC'
AS
  EXECUTE DBT PROJECT ANALYTICS.DBT_PROJECTS.<project_name> ARGS = 'build --target prod --select marts.incident_backlog';
-- ALTER TASK ... RESUME;   -- only after the user approves
```

Don't schedule the same models in Airflow and in a Snowflake task.
