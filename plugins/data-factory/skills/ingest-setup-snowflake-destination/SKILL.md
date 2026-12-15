---
name: ingest-setup-snowflake-destination
description: Point a dlt pipeline at Snowflake the way the platform expects - personal dev schema for branch work, prod raw written only by the scheduled DAG, frozen column contracts in prod, grants written for the platform team. Use when promoting an ingestion pipeline from DuckDB to Snowflake.
---

# Set up the Snowflake destination (ingestion repo)

Read `## Platform → Snowflake` in CLAUDE.md first: databases, dev schema pattern,
roles and warehouses. Never guess a database or role name.

## Environments

| Where | Database | Schema (dlt `dataset_name`) | Who writes it |
|---|---|---|---|
| Laptop / branch | dev database | personal: the `dev_schema_pattern`, e.g. `CLM_RAW_MAX` | the developer, with the developer role |
| CI | dev database | `<SOURCE>_RAW_CI_<build id>`, dropped after | the CI service user |
| Prod | prod database | `<SOURCE>_RAW` | **only the scheduled Airflow DAG** |

Branch work never writes to the prod database. The factory's gate on
`DLT_DESTINATION=snowflake` covers dev loads. Prod loads only happen in Airflow,
after merge.

Make the dataset name come from the environment, not from code:
```python
dataset_name=os.getenv("DLT_DATASET", f"{SOURCE}_raw_{getpass.getuser()}")
```

## Types and contracts

1. Review the schema dlt inferred on DuckDB (`dlt pipeline <name> schema`) and set
   column hints for keys, decimals and timestamps.
2. Schema contracts:
   - dev: `{"tables": "evolve", "columns": "evolve", "data_type": "freeze"}`
   - prod: `{"tables": "evolve", "columns": "freeze", "data_type": "freeze"}`

   With columns frozen in prod, an upstream change fails the load loudly instead of
   silently changing what the dbt repo reads. Pair this with the dbt repo's
   `transform-check-sources-against-raw`.
3. Record the raw contract in `specs/<source>/contract.toml`. The ingestion repo
   owns it.

## Roles and grants

- Discovery uses the **Claude read-only role** (`discover-collect-snowflake-context`).
- Dev loads use the developer role. Prod loads use the loader service role, with
  key-pair (`platform-setup-secrets`).
- Claude never runs GRANT, CREATE ROLE or other account-level statements. It
  writes them in the PR for the grants owner named in CLAUDE.md:
  ```sql
  GRANT USAGE ON DATABASE <PROD_DB> TO ROLE <transformer_service>;
  GRANT SELECT ON ALL TABLES IN SCHEMA <PROD_DB>.<SOURCE>_RAW TO ROLE <transformer_service>;
  GRANT SELECT ON FUTURE TABLES IN SCHEMA <PROD_DB>.<SOURCE>_RAW TO ROLE <transformer_service>;
  ```

## First load to dev

1. `uv run python tools/factory.py run ingest-dev validate-dev` on DuckDB.
2. `DLT_DESTINATION=snowflake …`: the gate checks the DuckDB records first.
3. Run `ingest-validate-data` against the dev schema and compare it with DuckDB.
4. Record database, schema, tables and row counts in the PR.
