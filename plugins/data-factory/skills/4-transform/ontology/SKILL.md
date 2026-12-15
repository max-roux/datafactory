---
name: ontology
description: Write or update a business ontology (entities, identifiers, grain, relationships, states, metrics, questions) in GLOSSARY.md's terms, grounded in the loaded raw data. Use before designing a gold layer or a data product, or when business terms are unclear.
---

# Create ontology

The ontology models a domain in the words of `GLOSSARY.md`: identifiers, grain,
relationships, states, metrics and the questions it must answer. It never defines a
term itself; the glossary does. Everything downstream (CDM, dbt models, contracts on
published marts) is derived from it.

## Inputs

- The user's description of the business process and the questions they want answered
- Raw tables and validation findings (run records and `specs/<source>/` in the ingestion repo)
- `GLOSSARY.md`: the terms the ontology uses
- Any existing ontology in the repo (extend it, don't fork it)

## Output: `docs/ontology/<domain>.md`

```markdown
# <Domain> ontology

## Entities
### Incident
- Term: [Incident](../../GLOSSARY.md#incident)
- Identifier: `sys_id` (source), `incident_key` (warehouse)
- Grain: one row per incident
- Attributes: number, short description, opened_at, resolved_at, state, priority, category

### Assignment group
- Term: [Assignment group](../../GLOSSARY.md#assignment-group)

## Relationships
- Incident → Assignment group: many-to-one, optional (may be unassigned)

## States and lifecycles
- Incident state: New → In Progress → On Hold → Resolved → Closed (Cancelled)
- "Open" = state not in (Resolved, Closed, Cancelled)

## Metrics
| Name | Definition | Formula sketch |
|---|---|---|
| incident_count | number of incidents | COUNT(DISTINCT incident_key) |
| open_incident_count | incidents currently open | COUNT where is_open |
| critical_backlog | open P1/P2 incidents opened > 7 days ago | ... |

## Business questions (must be answerable)
1. Which teams are falling behind on urgent incidents?
2. ...

## Open questions / assumptions
- ...
```

## Steps

1. Draft from the data and the user's words. Link every entity to its glossary term. For a
   term the glossary doesn't have yet, call the Skill tool with
   `mattpocock-skills:domain-modeling` to add it, then link it. Mark every inferred
   rule as *assumed*.
2. Ask the user to confirm metric definitions and "open/closed"-type rules — these
   are where answers go wrong.
3. Keep 5–15 business questions; they become the acceptance checks for the product and the consumer aggregates in `reconcile`.
4. Commit once approved: `docs: add <domain> ontology`.
