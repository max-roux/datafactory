---
name: discover-find-sql-database-source
description: Scope ingestion from a relational database (Postgres, SQL Server, Oracle, MySQL, Db2...) with dlt's sql_database source - driver, connection string, tables, incremental columns, backend. Use when the source is a database rather than an API.
---

# Find SQL database source

## 1. Ask

- Engine and version, host reachability from where the pipeline will run (laptop? Airflow worker? SPCS?)
- Read-only user available? Read replica preferred.
- Which schemas/tables, and which are large?
- CDC needed, or is incremental-by-column enough?

## 2. Pick driver and connection string (SQLAlchemy URL)

| Engine | Driver package | URL shape |
|---|---|---|
| Postgres | `psycopg2-binary` | `postgresql://user@host:5432/db` |
| SQL Server | `pyodbc` + ODBC 18 | `mssql+pyodbc://user@host/db?driver=ODBC+Driver+18+for+SQL+Server` |
| Oracle | `oracledb` | `oracle+oracledb://user@host:1521/?service_name=SVC` |
| MySQL | `pymysql` | `mysql+pymysql://user@host:3306/db` |

Password goes in `.dlt/secrets.toml` only (see `platform-setup-secrets`).

## 3. Profile the tables (read-only)

For each candidate table record: row count, primary key, an incremental column
(monotonic `updated_at` / rowversion / id), large text/blob columns, and any
types that need care (numeric precision, timezone-less timestamps, `money`, `xml`).

Use the engine's catalog (`information_schema.tables/columns`, `sys.tables`,
`all_tab_columns`). Don't run `SELECT *` on large tables; use `TOP`/`LIMIT`.

## 4. Decide

- **Backend**: `pyarrow` (default for speed) or `connectorx` for very large reads;
  `sqlalchemy` when types are exotic.
- **Per table**: `write_disposition` (`merge` with PK + incremental column,
  `append` for immutable logs, `replace` for small dimensions).
- **Reflection**: `reflection_level="full_with_precision"` when numeric precision matters.
- Tables with no incremental column and > ~10M rows: flag to the user (CDC or chunked replace).

Write the plan to `specs/<source>/source-plan.md` in the ingestion repo and hand off to `ingest-create-sql-database-pipeline`.
