---
name: create-transformation
description: Build the gold layer as dbt models (staging → intermediate → marts) from an approved CDM, with UNKNOWN members, surrogate keys and tests, running on DuckDB first and Snowflake second. Use after generate-cdm, or when adding facts/dimensions to an existing dbt project.
---

# Create transformation (dbt)

Default is dbt (the repo's standard). Use dlt Python transformations only if
the user asks.

## Layout (follow the repo's existing conventions if they differ)

```
models/
  staging/<source>/
    _<source>__sources.yml     # dlt dataset as a dbt source
    stg_<source>__incident.sql # rename, cast, no joins
  intermediate/<domain>/
    int_incident__labelled.sql # joins to lookups, business rules
  marts/<domain>/
    fact_incident.sql
    dim_assignment_group.sql
    _<domain>__models.yml      # descriptions + tests
```

## Profiles: DuckDB dev, Snowflake prod

```yaml
# profiles.yml (no secrets — env vars)
my_project:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: "{{ env_var('DUCKDB_PATH', '<pipeline_name>.duckdb') }}"
      schema: dev
    prod:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      authenticator: externalbrowser
      role: "{{ env_var('SNOWFLAKE_ROLE') }}"
      warehouse: "{{ env_var('SNOWFLAKE_WAREHOUSE') }}"
      database: ANALYTICS
      schema: "{{ env_var('DBT_SCHEMA', 'dbt_' ~ env_var('USER', 'dev')) }}"
```

Keep SQL portable between DuckDB and Snowflake: prefer dbt cross-db macros
(`dbt.dateadd`, `dbt.datediff`, `dbt.safe_cast`) and `dbt_utils`.

## Patterns

**Dimension with UNKNOWN member**
```sql
select * from (
    select {{ dbt_utils.generate_surrogate_key(['sys_id']) }} as assignment_group_key,
           name as assignment_group_name
    from {{ ref('stg_servicenow__sys_user_group') }}
)
union all
select * from (
    select 'UNKNOWN' as assignment_group_key, 'Unassigned' as assignment_group_name
)
```
Wrap each side of a top-level `UNION ALL` in `select * from (...)` — some
contexts need the model to be a single SELECT.

**Fact FK with fallback**
```sql
coalesce(g.assignment_group_key, 'UNKNOWN') as assignment_group_key
```

## Tests (in `_<domain>__models.yml`)

- PK: `unique`, `not_null`
- Every FK: `not_null` + `relationships` to its dimension
- Accepted values for small code sets
- One row-count or recency test on the fact (`dbt_utils.recency` or similar)

## Run order

1. `dbt build --target dev --select +fact_incident` (DuckDB). Fix until green.
2. `dbt build --target prod --select +fact_incident` against the branch schema in Snowflake.
3. Report: rows per model, 0 orphan FKs, 0 duplicate grains. On failure use `debug-transformation`.
