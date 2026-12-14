# Shelved skills

These skills are kept for later but are **not part of the plugin**, so Claude
doesn't load them. Move a folder back to `plugins/data-factory/skills/` once the
platform supports it.

| Skill | Shelved because |
|---|---|
| `create-snowflake-semantic-view`, `check-ai-readiness`, `create-cortex-agent` | Semantic views and Cortex agents are not in use or approved yet |
| `delegate-to-cortex-code` | Cortex Code is not part of the team's tooling |
| `create-snowflake-dynamic-tables`, `dbt-projects-on-snowflake` | Scheduling runs in Airflow (dbt DAG triggered by raw Datasets); running both would schedule the same models twice |

Their Snowflake SQL was never verified against the current docs. Check it before
reviving any of them.
