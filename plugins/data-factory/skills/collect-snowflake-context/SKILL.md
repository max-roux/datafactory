---
name: collect-snowflake-context
description: Before building anything, check Snowflake (and the repo) for data, models, semantic views or agents that already cover the requested entity, then ask the user whether to reuse, extend or build new. Use at the start of any new source or model request.
---

# Collect Snowflake context

Goal: avoid building a second copy of something that already exists.

## 1. Search the repo first (cheap)

- `grep -ri "<entity>" models/ pipelines/ snowflake/ dags/` (adapt to repo layout)
- Look at `models/**/schema.yml`, `sources.yml`, existing dlt pipelines, DAGs.

## 2. Search Snowflake (read-only)

Use the user's read-only connection (`snow sql -c <conn> -q "..."` or the
Snowflake MCP if connected). Never use an admin role for discovery.

```sql
-- tables / views whose name or comment mentions the entity
SELECT table_catalog, table_schema, table_name, table_type, row_count, last_altered, comment
FROM <db>.information_schema.tables
WHERE table_name ILIKE '%<entity>%' OR comment ILIKE '%<entity>%'
ORDER BY last_altered DESC;

-- columns that look like the entity's natural key
SELECT table_schema, table_name, column_name
FROM <db>.information_schema.columns
WHERE column_name ILIKE '%<key_hint>%';

SHOW SEMANTIC VIEWS IN ACCOUNT;      -- may need LIKE '%<entity>%'
SHOW AGENTS IN ACCOUNT;              -- if Cortex Agents are used
SHOW DYNAMIC TABLES IN DATABASE <db>;
```

Repeat for each database the user names. If `information_schema` access is
denied, say which role you used and ask; don't escalate.

## 3. Report and ask

Summarise in a short table: object, location, freshness (`last_altered`), rows,
owner/source if known. Then ask one question:

> I found X. Should I **reuse** it, **extend** it, or **build new** alongside it?

Record the answer in `docs/builds/<source>.md`. If nothing is found, say so and
continue to `find-source`.
