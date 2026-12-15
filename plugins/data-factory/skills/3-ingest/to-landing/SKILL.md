---
name: to-landing
description: "Land a dlt pipeline's raw data in Snowflake the platform's way: personal dev schema, prod raw written only by the DAG, frozen column contracts, grants written for the platform team. Use when promoting a pipeline from DuckDB to Snowflake."
---

# Land raw data in Snowflake (ingestion repo)

> **To review (D16):** the platform's landing approach isn't settled yet: where raw data
> lands, in which database and schema, and how. The steps below are working defaults.
> Say so to the person before relying on them, and update this skill once it's decided.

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
   `source-drift`.
3. Record the raw contract in `specs/<source>/contract.toml`. The ingestion repo
   owns it.

## Roles and grants

- Discovery uses the **Claude read-only role** (`steal-with-pride`).
- Dev loads use the developer role. Prod loads use the loader service role, with
  key-pair (`setup-credentials`).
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
3. Call the Skill tool with `raw-check` for the dev schema and compare it with DuckDB.
4. Record database, schema, tables and row counts in the PR.
