---
name: to-contract
description: "Write specs/<product>/contract.toml from spec.md: type, key, nullable, PII class and source column for every column. Use when a spec is approved and before building a pipeline or model."
---

# Write the data contract

1. Read `specs/<product>/spec.md` and `GLOSSARY.md`. Name columns with glossary terms.
   If a column needs a term the glossary doesn't have, call the Skill tool with
   `mattpocock-skills:domain-modeling` to add it first.
2. For each column, write in `specs/<product>/contract.toml`: type, key, nullable,
   PII class, source column.
3. Write each open point in `spec.md` under "Open questions".

Done when every column in `spec.md` has all five fields filled.
