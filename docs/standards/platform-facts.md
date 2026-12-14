# Platform facts: the section every project's CLAUDE.md must have

The plugin's skills hold **no organisation-specific values**. Each project repo
declares its platform facts in its own `CLAUDE.md`, under a `## Platform` heading,
and the skills read them from there. If a fact is missing, the skill stops and
asks for it. It never guesses.

Copy this block into the project's `CLAUDE.md` and fill it in. Mark anything
not yet known as `UNKNOWN`.

```markdown
## Platform

### Repos
- repo_role: ingestion | dbt              # what this repo is
- paired_repo: <git url of the other half>  # ingestion <-> dbt for the same domain
- domain: <domain / team name>
- git_host: <GitHub | Azure DevOps | GitLab | Bitbucket>
- ci: <GitHub Actions | Azure Pipelines | ...>
- tickets: <Jira project key>

### Snowflake
- account: <org-account>
- databases: dev=<DEV_DB>, prod=<PROD_DB>  # raw and analytics databases if they differ
- dev_schema_pattern: <e.g. DBT_{USER} or {SOURCE}_RAW_{USER}>
- roles: developer=<ROLE>, claude_read_only=<ROLE>, loader_service=<ROLE>, transformer_service=<ROLE>
- warehouses: dev=<WH>, prod=<WH>
- classified_schemas: <list Claude must never query>
- grants_owner: <team that runs GRANTs>

### Authentication
- people: externalbrowser (SSO)
- services: key-pair; keys in <vault name>, injected into pods as <secret mechanism>

### Orchestration
- airflow_version: <2.x | 3.x | UNKNOWN>
- runtime: KubernetesPodOperator with one image per repo
- image_registry: <registry/path>
- dag_location: <path in the ingestion/orchestration repo>

### dbt (dbt repo only)
- dbt_version: <x.y>
- conventions: <layer names, prefixes, materialisations: or link to the style guide>
- packages: vendored in <path> (dbt Hub not reachable) | none
- prod_manifest: <url/path of the latest prod manifest.json | UNKNOWN>

### Python
- python_version: <3.11 | 3.12>
- package_index: <Artifactory URL is configured in uv.toml/pip.ini, not here>
```
