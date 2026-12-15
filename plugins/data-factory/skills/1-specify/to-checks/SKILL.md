---
name: to-checks
description: Turn spec.md into acceptance checks (metric worked examples, key uniqueness and not-null) that fail before anything is built. Use after the contract is written and before any pipeline or model work.
---

# Write acceptance checks

Call the Skill tool with `mattpocock-skills:tdd` and follow it, with data checks as the tests:

1. For each metric's worked example in `spec.md`, write a check asserting that number.
2. For each key in `contract.toml`, write a uniqueness and a not-null check.
3. Call the Skill tool with `run-station` to run the checks. Each one must go red.

Done when every metric and key has a check and every check is red.
Then tell the person to run `/mattpocock-skills:to-tickets` (only a person can start it):
one tracer-bullet ticket per source → mart path.
