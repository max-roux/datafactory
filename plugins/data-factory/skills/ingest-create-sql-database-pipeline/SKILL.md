---
name: ingest-create-sql-database-pipeline
description: Build a dlt sql_database pipeline that copies selected tables from a relational database with per-table incremental/merge settings, developed on DuckDB. Use after discover-find-sql-database-source.
---

# Create SQL database pipeline

```python
import os
import dlt
from dlt.sources.sql_database import sql_database, sql_table

TABLES = {
    # table: (incremental column or None, primary key, write disposition)
    "customers": ("updated_at", "customer_id", "merge"),
    "orders":    ("updated_at", "order_id",    "merge"),
    "countries": (None,         "code",        "replace"),
}

@dlt.source
def db_source():
    for name, (cursor, pk, wd) in TABLES.items():
        yield sql_table(
            table=name,
            schema=dlt.config["sources.db.schema"],
            backend="pyarrow",
            reflection_level="full_with_precision",
            incremental=dlt.sources.incremental(cursor) if cursor else None,
            primary_key=pk,
            write_disposition=wd,
        )

if __name__ == "__main__":
    p = dlt.pipeline(
        pipeline_name="<db>",
        destination=os.getenv("DLT_DESTINATION", "duckdb"),
        dataset_name="<db>_raw",
    )
    info = p.run(db_source())
    info.raise_on_failed_jobs()
    print(info)
```

Credentials come from `[sources.sql_database.credentials]` or
`[sources.db.credentials]` in `.dlt/secrets.toml` — match the key to how you
pass them (`sql_table(credentials=dlt.secrets["sources.db.credentials"], ...)`).

## Steps

1. Start with one small table, then add the rest.
2. Dev run with `.add_limit(1)` per table if tables are big.
3. Re-run to prove incremental loads pick up ~0 rows.
4. Compare row counts source vs destination per table (`ingest-validate-data`).
5. For tables without a reliable cursor, agree with the user: full `replace`
   on a schedule, or chunked backfill.

## Pitfalls

- `pyarrow` backend + timezone-naive source timestamps: decide the timezone and set
  column hints; Snowflake will store `TIMESTAMP_TZ` / `TIMESTAMP_NTZ` accordingly.
- Very wide tables: use `table_adapter_callback` or `included_columns` to drop blobs.
- Never run against a primary OLTP node at peak hours without the owner's OK.
