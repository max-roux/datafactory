---
name: transform-check-sources-against-raw
description: Compare the dbt repo's sources.yml with the live raw tables in Snowflake (columns and types from information_schema, read-only role) to catch upstream schema changes before they break a run. Use in dbt CI on every PR, after an ingestion change, and when a source column goes missing.
---

# Check sources against raw (dbt repo)

The ingestion repo owns the shape of raw tables. This check makes the dbt repo
find out about a change in its **next PR**, not in tomorrow's failed prod run.

## What to compare

For every source table in `models/**/*sources*.yml` that declares columns:

| Finding | Severity |
|---|---|
| A declared column is missing in Snowflake | **error**: the model will fail |
| A declared `data_type` differs from Snowflake's | **error** if a model uses the column, otherwise a warning |
| A column exists in Snowflake but isn't declared | warning: decide whether to declare it |
| The source table is missing | **error** |

Run it against the database the target reads: dev for branch work and CI, prod
when checking a prod incident. Always use the read-only role.

## Query

```sql
SELECT table_schema, table_name, column_name, data_type
FROM <RAW_DB>.information_schema.columns
WHERE table_schema = UPPER('<source schema>')
ORDER BY table_name, ordinal_position;
```
Compare case-insensitively. Snowflake stores unquoted names in upper case.

## As a station

Make it a script so it runs the same way everywhere (`tools/check_sources.py`,
with the factory station `check-sources` in `factory.toml`):

1. Parse the `sources.yml` files with dbt's own parser (`dbt ls --resource-type
   source --output json`) rather than hand-parsing YAML.
2. Run the query above for each source schema.
3. Print a findings table and exit 1 on any error.

Until the script exists, run the query, compare by hand, and put the table in the PR.

## When it fails

The fix starts in the **ingestion repo**: either the change was intended (update
the raw contract there, then `sources.yml` here), or it wasn't (the ingestion
repo's frozen column contract should have stopped it, so find out why). Never
silence the check by deleting the column from `sources.yml`.
