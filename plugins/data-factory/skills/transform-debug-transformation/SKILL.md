---
name: transform-debug-transformation
description: Diagnose failing or wrong dbt models on Snowflake - compile and run the SQL in the dev schema, read query history, and find root causes such as quoting, timestamp types, contract mismatches, stale deferral state, fan-out joins or missing grants. Use when dbt build fails or numbers look wrong.
---

# Debug a transformation (Snowflake)

Loop: **reproduce → isolate → explain → fix → re-run through the factory.** Never
weaken a test to make it pass. If the test is wrong, say why and ask.

## 1. Reproduce

- `dbt build --target dev --select <model>`, using the same deferral flags as the
  failing run.
- Read `target/compiled/…/<model>.sql` and `target/run/…`.
- Run the compiled SQL in your dev schema (`snow sql -q` or the Snowflake MCP) to
  see Snowflake's raw error.
- For slow or odd runs, check query history (read-only role):
  ```sql
  SELECT query_id, query_text, error_message, total_elapsed_time, bytes_scanned
  FROM table(information_schema.query_history_by_user(result_limit => 50))
  ORDER BY start_time DESC;
  ```

## 2. Common Snowflake causes

| Symptom | Likely cause | Fix |
|---|---|---|
| `invalid identifier` | Quoted lower-case names vs Snowflake's upper-case | Match the raw schema's casing; don't quote identifiers in models |
| Contract error: data type mismatch | Model output type ≠ declared `data_type` (e.g. NUMBER(38,0) vs NUMBER(18,2)) | Cast explicitly in the model; never loosen the contract silently |
| Times off by hours | TIMESTAMP_NTZ vs _TZ vs _LTZ mixing | Cast to the repo's convention (CLAUDE.md) at staging |
| Works in prod, fails in dev (or the reverse) | Deferral reading a stale `prod_manifest` | Refresh `prod-state/`, or build the parents too |
| `relationships` test fails | Missing unknown member, or keys built differently in fact and dimension | Same key expression both sides, plus an unknown-member row |
| `unique` fails on a fact | Join fan-out | Check join cardinality; deduplicate at staging |
| Fewer rows than raw | Inner join dropping unmatched rows | Left join plus unknown member |
| `insufficient privileges` | Role lacks a grant | Write the GRANT for the grants owner in CLAUDE.md; never switch role |
| Source column missing | Raw shape changed upstream | Run `transform-check-sources-against-raw`; the fix starts in the ingestion repo |

## 3. Isolate

```sql
-- orphan keys
SELECT f.<fk>, COUNT(*) FROM <fact> f LEFT JOIN <dim> d ON f.<fk> = d.<pk>
WHERE d.<pk> IS NULL GROUP BY 1;
-- fan-out
SELECT <pk>, COUNT(*) FROM <fact> GROUP BY 1 HAVING COUNT(*) > 1;
```

## 4. Fix and record

Fix at the earliest layer that owns the problem: the ingestion repo, then
staging, intermediate, mart. Add a test that would have caught it. Re-run with
`platform-run-station`, and write the cause and fix in the PR.
