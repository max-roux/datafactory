---
name: platform-run-station
description: Run a factory station (ingest, validate, transform, tests) through tools/factory.py so it leaves a run record, read its result, and fix the cause when it fails. Use whenever a step of a data value stream needs running or a station gate blocks a command.
---

# Run a station

A **station** is one step of a value stream, defined in the project's
`factory.toml`. Running it through the factory writes a **run record** to
`runs/<branch>/`. Gates (prod dbt runs, Snowflake loads, opening a PR) only
open when the stations they need have a passing record for the **current
working tree**. The data-factory guard hook enforces this.

## Commands

```bash
uv run python tools/factory.py run ingest-dev validate-dev transform-dev   # stops at the first failure
uv run python tools/factory.py check validate-dev transform-dev            # exit 1 if a record is missing
uv run python tools/factory.py record gate-spec --status passed --note "approved by <name>"
uv run python tools/factory.py metrics                                     # pass rate, rework, lead time
```

## Rules

- Never write or edit files under `runs/` yourself. Only `tools/factory.py` writes records.
- Never weaken a check (contract, dbt test, pytest) to make a station pass. If a check is
  wrong, say why and ask before changing it.
- A gate says the records don't match the current code: run the stations it names. Don't
  look for another way to run the gated command.
- Human gates (spec approval, numbers sign-off, PR review) are recorded with
  `factory.py record` only after the person has approved, with their name in `--note`.

## When a station fails

1. Read the failing command's output in full, not just the last line.
2. **Reproduce** the failure with the smallest command (one dbt model, one table check).
3. Find the **root cause** before fixing: wrong grain, missing join key, type drift,
   source change. Fix it at the earliest layer that owns it (pipeline > staging > mart).
4. Rerun the station through the factory so the fix is recorded.
5. If the same station fails twice for different reasons, stop and report what you found.

## Reporting

After a station run, tell the person: which stations passed or failed, the key numbers
(rows, checks passed, tests), and the record path. Keep it to a few lines.
