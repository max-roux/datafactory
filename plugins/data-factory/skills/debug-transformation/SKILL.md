---
name: debug-transformation
description: Diagnose and fix failing or wrong dbt models - compile errors, DuckDB vs Snowflake dialect differences, failing tests, orphan foreign keys, fan-out duplicates and unexpected row counts. Use when dbt build fails or numbers look wrong.
---

# Debug transformation

Work in a loop: **reproduce → isolate → explain → fix → re-run**. Don't change
tests to make them pass unless the test is wrong, and say so if it is.

## 1. Reproduce

- `dbt build --select <model>` with the same target that failed.
- Read the compiled SQL: `target/compiled/.../<model>.sql` (and `target/run/...`).
- Run the compiled SQL directly (DuckDB CLI / `snow sql`) to see the raw error.

## 2. Common causes

| Symptom | Likely cause | Fix |
|---|---|---|
| Syntax error only on one engine | dialect (`::`, `QUALIFY`, date functions, `ILIKE`, `IFF`) | dbt cross-db macros or `{% if target.type == 'snowflake' %}` |
| Error near `UNION ALL` | model is not a single SELECT | wrap each side: `select * from (...)` |
| `relationships` test fails | missing UNKNOWN member, key built differently in fact and dim | same surrogate-key macro + `coalesce(..., 'UNKNOWN')` |
| `unique` fails on fact | join fan-out (one-to-many joined as one-to-one) | check join cardinality, dedupe in staging, `qualify row_number()` |
| Rows lower than raw | inner join dropping unmatched rows | left join + UNKNOWN |
| Labels NULL | lookup filtered on wrong table/element/language | inspect lookup table distinct values |
| Case/identifier errors on Snowflake | quoted lower-case identifiers | match dlt's casing; avoid quoting |
| Timestamps shifted | NTZ vs TZ | cast explicitly, one convention |

## 3. Isolate with queries

```sql
-- orphan FKs
select f.assignment_group_key, count(*)
from fact_incident f left join dim_assignment_group d using (assignment_group_key)
where d.assignment_group_key is null group by 1;

-- fan-out
select incident_key, count(*) from fact_incident group by 1 having count(*) > 1;
```

## 4. Fix and record

Fix at the earliest layer that owns the problem (pipeline > staging > intermediate > mart).
Add a test that would have caught it. Note cause and fix in `docs/builds/<source>.md`.
