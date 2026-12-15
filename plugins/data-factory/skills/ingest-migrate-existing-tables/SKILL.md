---
name: ingest-migrate-existing-tables
description: Take over Snowflake tables currently loaded by another tool (Fivetran, Airbyte, ADF, custom scripts) with a dlt pipeline without breaking downstream models or reports - parallel run, reconciliation, compatibility views and cutover. Use when replacing an existing ingestion tool.
---

# Migrate existing tables

Principle: **consumers must not notice.** Same names, same columns, same types,
same or better freshness. Nothing is dropped until the user approves cutover.

## 1. Inventory (read-only)

- Tables to migrate: columns, types, row counts, loader metadata columns
  (`_FIVETRAN_SYNCED`, `_AIRBYTE_*`, ...), soft-delete flags.
- Consumers: dbt `sources.yml`/refs, views, semantic views, BI reports. In Snowflake:
  `SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY` / `OBJECT_DEPENDENCIES` if the role can read them.
- Current load schedule and freshness.

## 2. Parallel load

Build the dlt pipeline (`discover-find-source` → `ingest-create-*-pipeline`) into a **new schema**
(e.g. `<SOURCE>_DLT`). Match natural keys and incremental logic to the old tool.

## 3. Reconcile

For each table compare old vs new: row counts, key sets (`EXCEPT` both ways), and
sums/hashes of important columns over a stable window. Explain every difference
(timing, deletes, type changes). Report as a table.

## 4. Compatibility layer

Map differences so consumers keep working:
- Column renames / casing → a view with the old names, or update dbt `sources.yml`
- Loader metadata columns consumers use → derive from `_dlt_load_id` / load time
- Type differences → explicit casts in the view

## 5. Cutover plan (user approves, admin may execute)

1. Pause old connector.
2. Final dlt incremental run, final reconciliation.
3. Point consumers: swap `sources.yml` schema, or `ALTER VIEW` / `ALTER TABLE ... SWAP WITH`.
4. Run downstream `dbt build` and report checks.
5. Keep old tables for an agreed period, then drop (separate PR).

Rollback: re-point consumers to the old schema and resume the old connector.
