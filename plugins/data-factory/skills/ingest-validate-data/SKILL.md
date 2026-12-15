---
name: ingest-validate-data
description: Validate data loaded by a dlt pipeline (DuckDB or Snowflake) - row counts vs source, key uniqueness, nulls, types, label/lookup coverage, freshness and incremental behaviour - and fix the pipeline when checks fail. Use after every load, before modelling, and when promoting DuckDB to Snowflake.
---

# Validate data

Run the checks, report a table of results, and fix root causes in the pipeline
code (not in downstream SQL) where possible.

## How to query

```python
import dlt
p = dlt.attach(pipeline_name="<name>")       # uses the last destination of that pipeline
with p.sql_client() as c:
    rows = c.execute_sql("SELECT COUNT(*) FROM incident")
```
Or `duckdb <name>.duckdb` / `snow sql -q` directly. Table names are relative to the dataset.

## Checks (per table)

| Check | SQL sketch | Pass |
|---|---|---|
| Row count vs source | `COUNT(*)` vs API total / source `COUNT(*)` | equal, or difference explained |
| PK unique | `SELECT pk, COUNT(*) FROM t GROUP BY 1 HAVING COUNT(*)>1` | 0 rows |
| PK not null | `COUNT(*) WHERE pk IS NULL` | 0 |
| Required fields | null rate per business-critical column | below agreed threshold |
| Types | `information_schema.columns` | timestamps are timestamps, amounts decimal |
| Labels / lookups | codes without a label in the lookup table | 0, or listed |
| Reference integrity | FK-ish columns that don't match a loaded parent | listed |
| Freshness | `MAX(<updated_col>)` vs now | within expected lag |
| Incremental | re-run pipeline → new rows ≈ 0 | yes |
| dlt bookkeeping | `_dlt_loads` latest status = 0 | yes |

## Reading the results

When a check fails, find out **why** before changing code. Common causes:
- Field defined on a parent/base table, so a filter or join misses it (e.g. ServiceNow
  `priority` on `task`, not `incident`).
- Reference fields return ids, not names — need a join to the referenced table.
- Coded values need a lookup/choice table.
- Pagination stopped early (count too low) or overlapped (duplicates).
- Timezone shifts in the incremental cursor.

## Report

```
incident        67 rows  PK ok  14 cols  priority labels 100%  fresh 2h
sys_user_group  52 rows  PK ok
FINDINGS: assignment_group holds sys_id → join sys_user_group in the model
```
Paste the report into the PR; the validate-dev run record keeps the pass/fail. When comparing DuckDB with
Snowflake, show both columns side by side.
