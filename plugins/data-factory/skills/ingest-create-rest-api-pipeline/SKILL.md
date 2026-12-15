---
name: ingest-create-rest-api-pipeline
description: Build a declarative dlt REST API pipeline (dlt.sources.rest_api) with auth, pagination, incremental loading, parent/child resources and merge keys, developed on DuckDB. Use for any JSON REST API without a suitable verified source.
---

# Create REST API pipeline

## Skeleton

```python
import os
import dlt
from dlt.sources.rest_api import rest_api_source

def make_source():
    return rest_api_source({
        "client": {
            "base_url": dlt.config["sources.<name>.base_url"],
            "auth": {"type": "bearer", "token": dlt.secrets["sources.<name>.token"]},
            # paginator set per API: "offset", "page_number", "cursor", "header_link", "json_link"
            "paginator": {"type": "offset", "limit": 1000,
                          "offset_param": "offset", "limit_param": "limit",
                          "total_path": None},
        },
        "resource_defaults": {
            "primary_key": "id",
            "write_disposition": "merge",
        },
        "resources": [
            {
                "name": "tickets",
                "endpoint": {
                    "path": "tickets",
                    "data_selector": "result",
                    "params": {
                        "updated_since": {
                            "type": "incremental",
                            "cursor_path": "updated_at",
                            "initial_value": "2024-01-01T00:00:00Z",
                        },
                    },
                },
            },
            {   # child resource: one call per parent row
                "name": "ticket_comments",
                "endpoint": {
                    "path": "tickets/{resources.tickets.id}/comments",
                },
                "include_from_parent": ["id"],
            },
        ],
    })

if __name__ == "__main__":
    pipeline = dlt.pipeline(
        pipeline_name="<name>",
        destination=os.getenv("DLT_DESTINATION", "duckdb"),
        dataset_name="<name>_raw",
    )
    info = pipeline.run(make_source())
    info.raise_on_failed_jobs()
    print(info)
```

Check the placeholder syntax (`{resources.tickets.id}` vs older
`{ticket_id}` + `resolve`) against the installed dlt version: `pip show dlt`.

## Steps

1. Fill config from the notes made in `discover-find-source` (auth, paginator, data selector, cursor).
2. First run with a limit: `make_source().add_limit(2)` — confirm pagination stops and
   rows look right: `dlt pipeline <name> info` and a quick query.
3. Remove the limit, run again, run a third time and confirm the incremental run
   loads ~0 new rows (proves the cursor works).
4. Add column hints for anything dlt infers wrongly (`columns={"amount": {"data_type": "decimal"}}`).
5. Nested lists become child tables (`tickets__tags`). Decide with the user whether to keep,
   flatten (`max_table_nesting`) or drop them.
6. Hand off to `platform-setup-secrets` and `ingest-validate-data`.

## Pitfalls

- Rate limits: set `"session"` retries or lower page size; don't hammer prod APIs.
- Timezones: store cursor values in UTC; check the API's filter format.
- Deletes are invisible to incremental loads — tell the user and agree a strategy
  (periodic full `replace`, or a deleted-records endpoint).
