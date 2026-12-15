---
name: ask-data
description: Answer a business question from published marts or a semantic view, using the read-only role, and cite the mart and the query. Use for "how many", "why did" and "compare" questions.
---

# Answer a business question

Query only as the read-only Claude role, and only published marts.

If a semantic view exists, query it with `SEMANTIC_VIEW()`; otherwise call the
Skill tool with `data:analyze`.

End the answer with the mart, the metric definition and the query used.

Done when the answer cites its mart and its query reruns to the same number.
