---
name: streamlit-app
description: Build or change a Streamlit in Snowflake app on published marts, deployed to the dev schema. Use when the user wants an app, a page or a dashboard in Snowflake.
---

# Build a Streamlit in Snowflake app

Call the Skill tool with `developing-with-streamlit` for the app code. Factory rules:

- Get the session with `get_active_session()`. Leave credentials out of the app.
- Read only published marts, or semantic views when they exist.
- Put app code in `apps/<product>/` with `snowflake.yml` and `environment.yml`.
- Deploy to your dev schema with `snow streamlit deploy`. Prod deploys run in CI.
- Title each page with the question from `spec.md` that it answers.

Done when the app runs in dev and every metric in `spec.md` shows its worked example.
