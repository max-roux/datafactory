---
name: setup-secrets
description: Set up dlt credentials safely - write a secrets template with placeholders, make sure real secrets are git-ignored, and let the user fill them in; also covers env vars and Airflow. Use whenever a pipeline needs source or destination credentials.
---

# Set up secrets

**Claude never writes, reads back, echoes or commits real credentials.** The
user types them in. Claude only writes placeholders.

## Steps

1. Ensure `.gitignore` has `.dlt/secrets.toml` (and `.env`). Commit that first if missing.
2. Write `.dlt/secrets.toml.example` (committed) with every key the pipeline needs:

   ```toml
   [sources.servicenow]
   instance = "<your-instance>"        # non-secret values can go to config.toml instead
   username = "<fill-me>"
   password = "<fill-me>"

   [destination.snowflake.credentials]
   database = "<ANALYTICS>"
   host = "<account_identifier>"        # e.g. orgname-accountname
   username = "<fill-me>"
   warehouse = "<WH_LOAD>"
   role = "<ROLE_LOADER>"
   authenticator = "externalbrowser"    # SSO for dev; use key-pair for service users
   # private_key = "<fill-me>"          # key-pair auth (PEM, base64 or path depending on dlt version)
   # private_key_passphrase = "<fill-me>"
   ```
3. Tell the user: `cp .dlt/secrets.toml.example .dlt/secrets.toml` and fill in values.
   Wait for them to confirm. Don't open the file afterwards; test with a run instead.
4. Non-secret settings (instance names, start dates, dataset names) go in
   `.dlt/config.toml`, which is committed.

## Other environments

- **Env vars** (CI, containers): sections joined by `__`, upper-case, e.g.
  `DESTINATION__SNOWFLAKE__CREDENTIALS__PASSWORD`, `SOURCES__SERVICENOW__PASSWORD`.
- **Airflow**: dlt reads a TOML blob from the Airflow Variable `dlt_secrets_toml`,
  or use a secrets backend. The user/platform team sets it — list the keys in the PR.
- **Snowpark Container Services**: source creds in Snowflake Secrets; the Snowflake
  destination uses the service's own identity, so no Snowflake password at all.

## If a secret leaks into git

Stop, tell the user immediately, and recommend rotating the credential. Rewriting
history is the user's call.
