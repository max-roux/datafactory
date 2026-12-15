---
name: ingest-create-filesystem-pipeline
description: Build a dlt filesystem pipeline that incrementally loads CSV/JSONL/Parquet files from S3, GCS, Azure Blob, SFTP or local folders, tracking new/modified files. Use when the source is files in storage.
---

# Create filesystem pipeline

```python
import os
import dlt
from dlt.sources.filesystem import filesystem, read_csv  # also read_jsonl, read_parquet

files = filesystem(
    bucket_url=dlt.config["sources.files.bucket_url"],   # s3://bucket/path, az://..., file:///...
    file_glob="exports/orders_*.csv",
)
files.apply_hints(incremental=dlt.sources.incremental("modification_date"))
orders = (files | read_csv()).with_name("orders")
orders.apply_hints(primary_key="order_id", write_disposition="merge")

if __name__ == "__main__":
    p = dlt.pipeline(
        pipeline_name="files",
        destination=os.getenv("DLT_DESTINATION", "duckdb"),
        dataset_name="files_raw",
    )
    info = p.run(orders)
    info.raise_on_failed_jobs()
    print(info)
```

Bucket credentials go in `[sources.filesystem.credentials]` (or the resource's
own section) in `.dlt/secrets.toml`.

## Steps

1. List what is there first: iterate `filesystem(...)` and print names, sizes,
   modification dates. Confirm the glob with the user.
2. Inspect 1–2 files: delimiter, encoding, header row, date formats, decimal separator.
   Pass reader options (`read_csv(sep=";", encoding="latin-1")`).
3. Load once, re-run to prove only new/modified files load.
4. Decide: is each file a full snapshot (`replace`, or `merge` on key) or a delta (`append`)?
5. Add `_file_name` / `modification_date` lineage columns if the user needs to trace rows.

## Pitfalls

- Re-uploaded files with a new modification date reload — fine with `merge`, duplicates with `append`.
- Mixed schemas across files: use schema contracts (`ingest-setup-snowflake-destination`) to catch drift.
