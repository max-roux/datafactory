---
name: publish
description: "Publish a mart to Snowflake consumers: public access, enforced contract, versioning, an exposure per consumer and a grant request for the platform team. Use when a mart is ready for a Streamlit app, a share or another team."
---

# Publish a mart

> **To review (D17):** it isn't settled whether this skill publishes a mart or a whole
> data product (marts, semantic view, app, contract and owner together). Today it
> publishes one mart. Say so to the person, and update this skill once it's decided.

1. Set the mart to `access: public`, contract enforced, versioned.
2. Add an exposure for each consumer (a Streamlit app, a share or a team), with the
   owner from `spec.md`.
3. Write the `GRANT` statements for each consumer role to `grants/<product>.sql`
   for the platform team to run. Don't run them yourself.

Done when `dbt build --select <mart>+` passes and `grants/<product>.sql` covers every
exposure.
