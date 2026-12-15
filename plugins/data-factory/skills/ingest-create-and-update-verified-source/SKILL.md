---
name: ingest-create-and-update-verified-source
description: Scaffold a dlt verified source (dlt init <source> duckdb), adapt it to the user's instance and entities, and update it safely later. Use when discover-find-source picked a verified source, or when an existing verified source needs new resources or a version bump.
---

# Create and update a verified source

## Create

1. `dlt init <source> duckdb` from the repo's pipelines folder. This copies the
   source code into `<source>/` and writes `.dlt/config.toml` and a
   `.dlt/secrets.toml` template.
2. Record the source version (from the scaffold or its `README`) in
   `specs/<source>/source-plan.md` and in a comment at the top of the pipeline file.
3. Read the scaffolded source code before changing it: which resources exist,
   which are selected by default, how incremental loading and auth work.
4. Write `pipelines/<source>_pipeline.py` that:
   - selects only the agreed resources: `source.with_resources("incident", "sys_user_group")`
   - takes destination from env: `destination=os.getenv("DLT_DESTINATION", "duckdb")`
   - uses a stable `pipeline_name` and `dataset_name` (agreed with the user)
   - prints `load_info` and fails loudly: `load_info.raise_on_failed_jobs()`
5. Run a small dev load: if the source supports it, `.add_limit(2)` pages first.

## Adapt to the user's instance

Typical changes — keep each as a small, commented diff so a future update can be re-applied:
- extra fields / tables (e.g. a lookup table like `sys_choice`)
- filters (e.g. a parent-table filter when a field is defined on a parent table)
- incremental cursor and initial value
- `primary_key` and `write_disposition="merge"` where missing

Put instance-specific values in `.dlt/config.toml`, not in code.

## Update later

1. Scaffold the new version into a temp folder (`dlt init <source> duckdb` in `/tmp/x`).
2. `diff -ru <repo>/<source> /tmp/x/<source>` and show the user upstream changes.
3. Re-apply local adaptations on top. Run a DuckDB load and `ingest-validate-data`
   before touching Snowflake.
4. Commit as `pipeline: bump <source> verified source to vX.Y`.
