# Decisions

These decisions shape the skills. Facts marked *to verify* are working
defaults until checked against the real platform.

| # | Decision | Status |
|---|---|---|
| D1 | Each domain has two repos: ingestion and orchestration (dlt, raw contracts, Airflow DAGs), and dbt (models, contracts, exposures). Ingestion PRs merge first | decided |
| D2 | A Snowflake database per environment. Branch work goes in a personal dev schema. Prod is written only by scheduled Airflow runs | to verify |
| D3 | People sign in with SSO (`externalbrowser`). Service users use key-pair, with keys in the vault, injected into pods. No passwords | to verify |
| D4 | Airflow runs one image per repo as Kubernetes pods. The ingestion DAG emits a Dataset, and the dbt DAG is scheduled on it. Written for 2.10 (`Dataset`), renamed `Asset` in 3 | runtime to verify; version unknown |
| D5 | dbt dev and CI run on Snowflake, building only what changed (`state:modified+` with `--defer`). Without a prod manifest, the domain folder is built in full | decided; manifest location unknown |
| D6 | dbt packages are vendored into the repo (dbt Hub not reachable); Python 3.11 or 3.12 through the Artifactory mirror | to verify |
| D7 | dbt conventions live in each repo's CLAUDE.md; skills read them | decided |
| D8 | The ingestion repo owns the raw contract. Prod freezes columns. dbt CI checks `sources.yml` against live raw tables | decided |
| D9 | Other teams' data is used as sources. Published marts carry enforced model contracts and exposures | decided |
| D10 | Claude uses a dedicated read-only role for discovery and never touches classified schemas. Grants are written for the platform team, never run by Claude | to verify |
| D11 | PR gates and CI are tool-neutral (git host not assumed) | decided |
| D12 | All batch ingestion types stay supported; streaming (Kafka) is out of scope | decided |
| D13 | Semantic views, Cortex agents and Cortex Code delegation are in the plugin (serve and platform). Snowflake-native scheduling (dynamic tables, dbt Projects on Snowflake) is out of scope and its skills are removed: Airflow schedules | decided; revived skills' SQL to verify |
| D14 | The factory repo is owned by its maintainer and public, in a personal account (github.com/max-roux/datafactory); no organisation-specific values inside it | decided |
| D15 | The first pilot is a consolidation: merging existing builds into one v1 data product, measured by lead time per step, first-time pass rate, Claude's share of steps, review comments, and reconciliation against today | decided |
| D16 | How raw data lands in Snowflake (database, schema, method) is the platform's call. `to-landing` holds working defaults until then | to review |
| D17 | Whether `publish` publishes a single mart or a whole data product | to review |
