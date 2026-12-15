---
name: table-xray
description: Profile a mart or source table (null rate, distinct count and a verdict per column) and log issues in spec.md. Use before analysis or modelling, or when a table's quality is in doubt.
---

# Profile a table

Call the Skill tool with `data:explore-data` for the table, using the read-only Claude role.
Write each issue it finds in `spec.md` under "Open questions".

Done when every column has a null rate, a distinct count and a verdict.
