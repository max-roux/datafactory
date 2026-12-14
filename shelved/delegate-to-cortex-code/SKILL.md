---
name: delegate-to-cortex-code
description: Hand Snowflake-specific work (account admin, Snowsight objects, Cortex features, semantic view/agent tooling, readiness checks) from Claude Code to Snowflake Cortex Code (CoCo) with a precise brief, then verify the result in the repo. Use when a step is better done by CoCo or needs Snowflake-native tooling Claude doesn't have.
---

# Delegate to Cortex Code

Claude stays the owner of the branch, the repo and the plan. CoCo does a bounded
Snowflake task and Claude checks the result.

## When to delegate

- Snowflake-native tooling only CoCo has (its agent-building or readiness skills, Snowsight-only features)
- Account-level work under a role Claude's connection doesn't have
- The user prefers CoCo for a step

Don't delegate pipeline code, dbt models or anything that must live in git — do those here.

## How

If the `snowflake-cortex-code` plugin is installed, use its `cortex-run` skill
(the user triggers it with `$cortex-run` / `/cortex-run`). If the Cortex Code CLI is
missing, use `cortex-setup` or ask the user to install it.

Write the brief as a self-contained prompt:

```
Context: branch feat/<...>, gold tables in ANALYTICS.<SCHEMA> (list), semantic view
<FQN> (DDL in snowflake/semantic_views/<name>.sql).
Task: <one bounded task>, e.g. "run the AI-readiness check on <FQN> and report the score and gaps".
Constraints: do not modify tables; do not create objects outside <SCHEMA>; ask before any CREATE/ALTER/GRANT.
Return: the SQL you ran, objects created/changed, and results.
```

## After

1. Pull any DDL CoCo created back into the repo (`GET_DDL('SEMANTIC_VIEW', '<fqn>')`,
   `DESCRIBE AGENT <fqn>`), so git stays the source of truth.
2. Re-run the relevant checks (parity, tests) yourself.
3. Log what was delegated in `docs/builds/<source>.md`.
