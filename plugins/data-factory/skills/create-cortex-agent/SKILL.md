---
name: create-cortex-agent
description: Create and test a Snowflake Cortex Agent that answers business questions through Cortex Analyst on a semantic view, with instructions and sample questions, after user approval. Use when the user wants business users to ask questions in plain English (Snowflake Intelligence / CoWork).
---

# Create Cortex Agent

## 1. Propose (get approval before creating)

- Name and display name, e.g. `INCIDENT_BACKLOG_AGENT` / "Incident Backlog (ServiceNow)"
- Location (db.schema) and the role that will own it
- Tools: usually **one** Cortex Analyst tool on the semantic view; add more only if needed
- Instructions: tone, what to do when a question is out of scope, default time window
- 3 sample questions taken from the ontology's business questions
- Warehouse for query execution

## 2. DDL — keep it in the repo: `snowflake/agents/<name>.sql`

```sql
CREATE OR REPLACE AGENT ANALYTICS.INCIDENT_BACKLOG.INCIDENT_BACKLOG_AGENT
  COMMENT = 'Answers questions about the ServiceNow incident backlog'
  PROFILE = '{"display_name": "Incident Backlog (ServiceNow)"}'
  FROM SPECIFICATION
  $$
  models:
    orchestration: auto
  instructions:
    response: "Answer concisely. Show a table, then a short chart if useful, then next steps."
    orchestration: "Use IncidentAnalyst for any question about incidents, teams, priorities or backlog."
    sample_questions:
      - question: "Which teams are falling behind on urgent incidents?"
      - question: "How many P1 and P2 incidents are open?"
      - question: "Which incidents have no assignment group?"
  tools:
    - tool_spec:
        type: "cortex_analyst_text_to_sql"
        name: "IncidentAnalyst"
        description: "Incident backlog by team, priority, state and category from INCIDENT_BACKLOG_SV."
  tool_resources:
    IncidentAnalyst:
      semantic_view: "ANALYTICS.INCIDENT_BACKLOG.INCIDENT_BACKLOG_SV"
      execution_environment:
        type: "warehouse"
        warehouse: "WH_ANALYTICS"
  $$;
```

Check the current `CREATE AGENT` docs for field names before running.

## 3. Test

- Ask each sample question plus 3–5 others from the ontology (via Snowsight, the
  Cortex Agents REST API, or the UI the business uses).
- For each: does the generated SQL use the right metric? Does the number match the
  parity query? Record pass/fail.
- If answers are wrong, fix the **semantic view** (descriptions, synonyms, verified
  queries) before tweaking agent instructions.

## 4. Access

Write the grants for the business role (USAGE on agent, SELECT on semantic view and
underlying tables, USAGE on warehouse). An admin runs them if the user's role can't.
