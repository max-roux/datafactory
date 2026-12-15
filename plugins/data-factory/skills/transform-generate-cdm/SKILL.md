---
name: transform-generate-cdm
description: Generate a canonical/conceptual data model (CDM.dbml) - star schema of facts and dimensions with keys, grain and references - from an approved ontology and the raw tables. Use after transform-create-ontology and before writing dbt models.
---

# Generate CDM

## Output: `docs/cdm/<domain>.dbml`

```dbml
Project incident_backlog { database_type: 'Snowflake' }

Table fact_incident {
  incident_key varchar [pk, note: 'hash of source sys_id']
  incident_number varchar [not null, unique]
  assignment_group_key varchar [not null, ref: > dim_assignment_group.assignment_group_key]
  priority_key varchar [not null, ref: > dim_priority.priority_key]
  incident_state_key varchar [not null, ref: > dim_incident_state.incident_state_key]
  category_key varchar [not null, ref: > dim_category.category_key]
  opened_at timestamp_tz
  resolved_at timestamp_tz
  is_open boolean
  age_days number
  Note: 'Grain: one row per incident'
}

Table dim_assignment_group {
  assignment_group_key varchar [pk]
  assignment_group_name varchar
  Note: 'Includes UNKNOWN member for unassigned incidents'
}
```

## Rules

- Every fact states its **grain** in a Note.
- Surrogate keys: deterministic hash of the natural key, using the repo's key macro if it has one, else `md5(cast(<key> as varchar))`. No `dbt_utils` unless it's vendored (CLAUDE.md).
- Every FK is `not null`; each dimension gets an **UNKNOWN** member (key `'-1'` or
  `'UNKNOWN'`) so facts never carry NULL FKs.
- Small code/label sets (priority, state, category) become their own dimensions
  built from the lookup/choice table, not hard-coded CASE statements.
- Timestamps: pick one timezone convention and say it in the Project note.
- Name things in the ontology's language; synonyms go in the ontology and column descriptions, not in column names.

## Steps

1. Map each ontology entity to a fact or dimension; each metric to fact columns.
2. Map each column to its raw source column in a short table in the same PR
   (`target column ← raw table.column, transformation`).
3. Show the DBML to the user (optionally render with dbdiagram.io) and get approval.
4. Commit: `docs: add <domain> CDM`. Hand off to `transform-create-transformation`.
