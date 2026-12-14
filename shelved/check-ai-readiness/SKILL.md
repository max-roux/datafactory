---
name: check-ai-readiness
description: Score how ready a semantic view is for natural-language questions (0-100) - business-question coverage, descriptions, synonyms, metric parity, verified queries, ambiguity - and list the fixes. Use after creating a semantic view and before creating an agent.
---

# Check AI readiness

## Scoring (100 points)

| Area | Points | How to measure |
|---|---|---|
| Demand coverage | 35 | Share of ontology business questions answerable by the semantic view (write the `SEMANTIC_VIEW(...)` query for each; unanswerable = 0) |
| Metric correctness | 20 | Parity checks from `create-snowflake-semantic-view` (all match = 20) |
| Descriptions | 15 | Share of tables, dimensions, metrics with a meaningful COMMENT |
| Synonyms | 10 | Ontology synonyms present on the right objects |
| Ambiguity | 10 | No two dimensions/metrics with near-identical names or meanings; clear time dimension |
| Verified queries / instructions | 10 | Verified queries or custom instructions for the top questions |

## Steps

1. Read `docs/ontology/<domain>.md` business questions and the semantic view (`DESCRIBE SEMANTIC VIEW`).
2. For each question, write the semantic-view query and run it. Mark answered / partial / no.
3. Score each area; show the table and total.
4. List fixes, highest impact first, e.g.
   - "Add `resolved_date` dimension → unlocks 2 questions"
   - "Add comment to `priority_rank`"
5. Apply fixes only with the user's OK, then re-score.

If Snowflake offers its own readiness/evaluation tooling in the account, run it too
and report both scores.
