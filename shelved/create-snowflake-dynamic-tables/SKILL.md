---
name: create-snowflake-dynamic-tables
description: Keep gold-layer models fresh with Snowflake dynamic tables (target lag, refresh mode, warehouse), preferably via dbt's dynamic_table materialization, after user approval of cost and lag. Use when the user wants the model to refresh automatically inside Snowflake instead of scheduled dbt runs.
---

# Create Snowflake dynamic tables

## Decide with the user first

- Required freshness (target lag): `'15 minutes'`, `'1 hour'`, `'1 day'`, or `DOWNSTREAM`
- Warehouse and expected cost (each refresh consumes credits)
- Is incremental refresh possible? (no non-deterministic functions, supported joins/aggregates)
- Dynamic tables vs Airflow-scheduled dbt (`platform-schedule-in-airflow`): don't run both on the same model

## Preferred: dbt materialization

```sql
{{ config(
    materialized='dynamic_table',
    snowflake_warehouse='WH_TRANSFORM',
    target_lag='1 hour',
    refresh_mode='AUTO',
    on_configuration_change='apply'
) }}
select ...
```
Set leaf marts to a real lag and intermediates to `target_lag='downstream'`.
Because DuckDB has no dynamic tables, guard the config:
`materialized=('dynamic_table' if target.type == 'snowflake' else 'table')`.

## Plain SQL (if not using dbt)

```sql
CREATE OR REPLACE DYNAMIC TABLE ANALYTICS.INCIDENT_BACKLOG.FACT_INCIDENT
  TARGET_LAG = '1 hour'
  WAREHOUSE = WH_TRANSFORM
  REFRESH_MODE = AUTO
AS SELECT ...;
```

## Verify

```sql
SHOW DYNAMIC TABLES IN SCHEMA ANALYTICS.INCIDENT_BACKLOG;   -- check refresh_mode actually chosen
SELECT * FROM TABLE(INFORMATION_SCHEMA.DYNAMIC_TABLE_REFRESH_HISTORY(
  NAME => 'ANALYTICS.INCIDENT_BACKLOG.FACT_INCIDENT')) ORDER BY refresh_start_time DESC LIMIT 10;
```
If `refresh_mode` fell back to FULL, tell the user why (from `refresh_mode_reason`) and the cost impact.
Re-run the semantic view parity checks after the switch.
