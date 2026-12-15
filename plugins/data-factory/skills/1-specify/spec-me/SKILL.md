---
name: spec-me
description: Grill a data request (Jira ticket or pasted text) into specs/<product>/spec.md, with a worked example for every metric.
disable-model-invocation: true
---

# Grill a data request into a spec

Call the Skill tool with `mattpocock-skills:grilling` for the request: a Jira ticket read through the
Atlassian MCP, or pasted text.

Seed the design tree with these branches:

- **Decision**, and who makes it
- **Grain**
- **Metrics**: formula, filters, and one worked example with real numbers
- **Sources** the consumer trusts
- **Freshness**
- **Out of scope**

Record new terms in `GLOSSARY.md` and hard-to-reverse choices as ADRs in `docs/adr/`:
call the Skill tool with `mattpocock-skills:domain-modeling`.

Done when the frontier is empty and every metric has a worked example.
Then write `specs/<product>/spec.md` from `specs/_template.md`.
