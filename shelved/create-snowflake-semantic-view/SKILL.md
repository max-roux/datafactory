---
name: create-snowflake-semantic-view
description: Design, create and verify a Snowflake semantic view over the gold layer for Cortex Analyst and Snowflake agents - tables, relationships, facts, dimensions, metrics, synonyms, comments - and prove every metric matches plain SQL. Use after the gold layer is built in Snowflake.
---

# Create Snowflake semantic view

## 1. Design (show to the user before creating)

From the ontology and CDM, list:
- Logical tables (one per fact/dimension) with primary keys
- Relationships (fact FK → dimension PK)
- Dimensions with **comments** and **synonyms** (from the ontology)
- Facts (row-level expressions) and metrics (aggregates) with exact definitions
- Filters encoded as metrics/dimensions (e.g. `is_open`, `critical_backlog`)
- 3–5 verified queries if the account supports them

Get approval on the design. Metric definitions are the main risk.

## 2. DDL — keep it in the repo: `snowflake/semantic_views/<name>.sql`

Clause order matters: TABLES, RELATIONSHIPS, FACTS, DIMENSIONS, METRICS, COMMENT.

```sql
CREATE OR REPLACE SEMANTIC VIEW ANALYTICS.INCIDENT_BACKLOG.INCIDENT_BACKLOG_SV
  TABLES (
    incidents AS ANALYTICS.INCIDENT_BACKLOG.FACT_INCIDENT
      PRIMARY KEY (incident_key)
      WITH SYNONYMS ('tickets', 'cases')
      COMMENT = 'One row per incident',
    groups AS ANALYTICS.INCIDENT_BACKLOG.DIM_ASSIGNMENT_GROUP
      PRIMARY KEY (assignment_group_key)
      WITH SYNONYMS ('teams', 'queues'),
    priorities AS ANALYTICS.INCIDENT_BACKLOG.DIM_PRIORITY
      PRIMARY KEY (priority_key)
  )
  RELATIONSHIPS (
    incident_to_group AS incidents (assignment_group_key) REFERENCES groups,
    incident_to_priority AS incidents (priority_key) REFERENCES priorities
  )
  FACTS (
    incidents.age_days AS age_days COMMENT = 'Days since opened'
  )
  DIMENSIONS (
    groups.team_name AS assignment_group_name WITH SYNONYMS = ('team') COMMENT = 'Responsible team',
    priorities.priority AS priority_label COMMENT = 'P1 Critical .. P5 Planning',
    incidents.is_open AS is_open,
    incidents.opened_date AS DATE(opened_at)
  )
  METRICS (
    incidents.incident_count AS COUNT(DISTINCT incident_key),
    incidents.open_incident_count AS COUNT_IF(is_open),
    incidents.critical_backlog AS COUNT_IF(is_open AND priority_rank <= 2 AND age_days > 7)
      COMMENT = 'Open P1/P2 incidents opened more than 7 days ago'
  )
  COMMENT = 'Incident backlog by team, priority and state';
```

Verify each clause against the current `CREATE SEMANTIC VIEW` docs before running; the
syntax is still evolving.

## 3. Create

Run in the branch schema first. Then `DESCRIBE SEMANTIC VIEW <name>;`.

## 4. Parity checks (must all match)

For each metric, compare the semantic view with hand-written SQL on the gold tables:

```sql
SELECT * FROM SEMANTIC_VIEW(
  ANALYTICS.INCIDENT_BACKLOG.INCIDENT_BACKLOG_SV
  METRICS incidents.open_incident_count
  DIMENSIONS groups.team_name
);
-- vs
SELECT d.assignment_group_name, COUNT_IF(f.is_open)
FROM FACT_INCIDENT f JOIN DIM_ASSIGNMENT_GROUP d USING (assignment_group_key)
GROUP BY 1;
```

Cover: each metric alone, each metric × each main dimension, and one filtered case.
Report "N/N checks matched". Any mismatch blocks the gate.

## 5. Grants (write, don't run, unless the user's role owns them)

```sql
GRANT SELECT ON SEMANTIC VIEW <name> TO ROLE <ANALYST_ROLE>;
```
