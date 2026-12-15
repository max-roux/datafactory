---
name: transform-create-transformation
description: Build or change dbt models in a team's dbt repo following that repo's own conventions (read from CLAUDE.md), developing in a personal Snowflake dev schema, building only what changed plus downstream, with tests, enforced contracts on published marts and exposures for consumers. Use for any new or changed dbt model.
---

# Create a transformation (dbt repo)

## 0. Read before writing

- `## Platform → dbt` in CLAUDE.md: dbt version, **conventions** (layer names,
  prefixes, materialisations), vendored packages, `prod_manifest`.
- Three existing models in the same layer and folder: copy their style, don't
  invent one.
- The spec and data model for the product (`transform-create-ontology`, `transform-generate-cdm`).

Don't assume `dbt_utils` or any other package. Use a macro only if it's vendored
in the repo (see `packages:` in CLAUDE.md). Otherwise write the SQL, for example
surrogate keys as `md5(cast(<key> as varchar))`, or the repo's own key macro if
there is one.

## 1. Where it runs

| Target | Where | Used for |
|---|---|---|
| `dev` | Snowflake dev database, personal schema (`dev_schema_pattern`), SSO | Claude and developers on a branch |
| `ci` | Snowflake dev database, schema per build | PR checks |
| `prod` | Prod database | **Only the scheduled Airflow run.** Gated for everyone else |

No DuckDB in the dbt repo: raw data and other teams' marts live in Snowflake.

## 2. Build only what changed

If `prod_manifest` is set, download it to `prod-state/`, then:
```bash
dbt build --target dev --select state:modified+ --defer --state prod-state
```
Unchanged parents are read from prod, so you build and test only your change and
everything downstream of it.

If `prod_manifest` is `UNKNOWN`, build the domain folder instead:
```bash
dbt build --target dev --select <domain folder>+
```
It's slower but correct. Say in the PR that slim CI isn't available yet.

Run builds through the factory (`platform-run-station transform-dev`) so they leave records.

## 3. What every change ships with

- Tests: `unique` and `not_null` on every primary key; `relationships` on every
  foreign key; `accepted_values` on small code sets.
- **Published marts** (anything another team or tool consumes) get an enforced
  contract:
  ```yaml
  models:
    - name: <mart>
      config:
        contract: {enforced: true}
      columns:
        - name: <col>
          data_type: <snowflake type>
          constraints: [{type: not_null}]
  ```
  A breaking change to a contracted model (a removed or renamed column, or a
  changed type) is a new model version, not an edit. Flag it with
  `transform-impact-analysis`.
- Exposures for every known consumer (app, notebook, dashboard, other team), so
  impact analysis can see them.
- Descriptions on models and published columns.

## 4. Before the PR

Run `transform-impact-analysis` and paste its report into the PR. The prod run happens after
merge, in Airflow. Never from a laptop.
