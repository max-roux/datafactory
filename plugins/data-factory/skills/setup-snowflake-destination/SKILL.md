---
name: setup-snowflake-destination
description: Prepare and run the first dlt load into Snowflake - target database/schema, role and grants, identifier casing, column types, schema contracts and staging - after the pipeline is validated on DuckDB. Use when promoting a pipeline from DuckDB to Snowflake.
---

# Set up Snowflake destination

## Before the first load (decide with the user)

| Decision | Default | Notes |
|---|---|---|
| Database / schema | `ANALYTICS.<SOURCE>` | `dataset_name` becomes the schema |
| Role / warehouse | loader role, small load WH | needs USAGE on DB/WH, CREATE TABLE in schema |
| Identifier casing | dlt default (case-insensitive, upper-case in Snowflake) | don't mix quoted lower-case names |
| Types | review inferred schema | set hints for decimals, timestamps, ids stored as text |
| Schema contract | `evolve` in dev, stricter in prod | catches upstream drift |
| Staging | none for small loads | S3/Azure/internal stage for large loads |

Check grants with the user's role (read-only):
```sql
SHOW GRANTS TO ROLE <ROLE_LOADER>;
```
If something is missing, write the GRANT statements for an admin — don't run them.

## Lock down types and contracts

Review the DuckDB schema first: `dlt pipeline <name> schema` (or `info`). Then set hints:

```python
source.<resource>.apply_hints(
    columns={
        "sys_id": {"data_type": "text", "nullable": False},
        "opened_at": {"data_type": "timestamp"},
        "amount": {"data_type": "decimal", "precision": 18, "scale": 2},
    },
)
info = pipeline.run(
    source,
    schema_contract={"tables": "evolve", "columns": "evolve", "data_type": "freeze"},
)
```

For prod, propose `columns: "freeze"` once the schema is stable.

## First load

1. `DLT_DESTINATION=snowflake python pipelines/<name>_pipeline.py`
2. Check `load_info` for failed jobs.
3. Run `validate-data` against Snowflake and compare with the DuckDB numbers.
4. Record database, schema, table list and row counts in `docs/builds/<source>.md`.

## Dev / prod separation

Use a different `dataset_name` (e.g. `<SOURCE>_DEV`) or database for branch
work, so a branch never writes into the prod schema. Promotion to prod happens
via the scheduled run after merge, not from a laptop.
