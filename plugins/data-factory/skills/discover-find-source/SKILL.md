---
name: discover-find-source
description: Decide how to ingest a new SaaS/API/file source with dlt - verified source, REST API config, or filesystem - by reading the source's own API docs and the dlt source catalogue. Use when the user names a system to load (ServiceNow, HubSpot, Jira, an S3 bucket...). For databases use discover-find-sql-database-source.
---

# Find source

## 1. Clarify the ask (one message)

- Which objects/entities (e.g. incidents, users, groups)? Full history or since a date?
- Which instance/tenant/region? Auth method available (OAuth, API key, basic)?
- Expected volume and freshness (hourly, daily)?

## 2. Look for an existing dlt source, in this order

1. **Verified source**: `dlt init --list-sources` (or `dlt init -l`) and check
   the dlt verified-sources repo/docs for the system. Note the version.
2. **dltHub context scaffold**: some dlt versions support
   `dlt init dlthub:<source> duckdb`, which scaffolds a REST API pipeline plus
   LLM docs for the API. Use it if available.
3. **REST API source** (`dlt.sources.rest_api`): any JSON REST API.
4. **Filesystem source** (`dlt.sources.filesystem`): files on S3/GCS/Azure/SFTP/local.
5. **Custom `@dlt.resource`**: only when none of the above fit (SOAP, odd auth, streaming).

## 3. Read the source's own docs

Use WebFetch on the official API reference. Capture, in `specs/<source>/source-plan.md` (ingestion repo):

- Base URL pattern and auth
- Endpoints for each entity, pagination style (offset, cursor, link header, page number)
- Incremental field (`updated_at`, `sys_updated_on`...) and its format/timezone
- Primary key, rate limits, max page size
- **Gotchas**: inherited/parent tables, reference fields that return ids not labels,
  lookup/choice tables for codes, soft deletes

## 4. Propose

Give the user one recommendation and the alternative, e.g.:

> Use the verified ServiceNow source (v1.1.0), adapted to your instance, loading
> `incident`, `sys_user_group`, `sys_choice`. Alternative: plain REST API config.

Then hand off to `ingest-create-and-update-verified-source`, `ingest-create-rest-api-pipeline`
or `ingest-create-filesystem-pipeline`.
