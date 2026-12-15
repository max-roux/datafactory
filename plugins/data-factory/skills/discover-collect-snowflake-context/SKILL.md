---
name: discover-collect-snowflake-context
description: Before building anything, look for existing tables, models and published data products that already cover the request - in the repos and in Snowflake with the read-only Claude role, never touching classified schemas - then ask whether to reuse, extend or build new. Use at the start of any new source, model or data product request.
---

# Collect Snowflake context

Goal: don't build a second copy of something that already exists, and don't cross
into data Claude must not see.

## Before any query

Read `## Platform → Snowflake` in CLAUDE.md:
- `claude_read_only` is the only role you query with. If it's missing, ask.
  Never use a developer, service or admin role for discovery.
- `classified_schemas`: never select from, describe or sample these. If a
  search result lands in one, report the object's name only and stop there.

## 1. Repos first (cheap)

- In this repo and its `paired_repo`: grep models, `sources.yml`, contracts
  (`specs/*/contract.toml`), DAGs and exposures for the entity.
- Published data products from other teams: their marts with enforced contracts.
  Reusing them means declaring them as **sources**.

## 2. Snowflake, metadata only

```sql
USE ROLE <claude_read_only>;
SELECT table_catalog, table_schema, table_name, table_type, row_count, last_altered, comment
FROM <db>.information_schema.tables
WHERE (table_name ILIKE '%<entity>%' OR comment ILIKE '%<entity>%')
  AND table_schema NOT IN (<classified_schemas>)
ORDER BY last_altered DESC;
```
Look at column names the same way. Sample rows (`LIMIT 20`) only from
non-classified schemas, and only when the shape matters.

If access is denied, say which role you used and what was denied. Never escalate
or try another role.

## 3. Report and ask

Give a short table: object, owner or domain, freshness, rows, whether it's a
published product with a contract. Then ask one question:

> Reuse it (as a source), extend it (in its owner's repo), or build new?

Extending another team's product means a PR to their repo, not a copy in yours.
