---
name: platform-setup-secrets
description: Set up credentials for dlt, dbt and Airflow without passwords - SSO in the browser for people, key-pair for service users with keys held in the vault and injected at runtime. Writes templates only; never handles real secrets. Use whenever a pipeline, dbt profile or DAG needs Snowflake or source credentials.
---

# Set up secrets

**Claude never writes, reads, echoes or commits real credentials.** It writes
templates with placeholders. People fill in their own, and the platform injects
service credentials. The guard hook blocks secrets files and secret-looking
content.

Read `## Platform → Authentication` in the project's CLAUDE.md first. If it's
missing, ask.

## The model

| Who | How they authenticate | Where the secret lives |
|---|---|---|
| A person, on a laptop | SSO: `authenticator = "externalbrowser"` | Nowhere: the browser handles it |
| CI, Airflow (service users) | Key-pair | The vault named in CLAUDE.md, injected into the pod as an env var or mounted file |
| Source systems (APIs, databases) | Whatever the source supports, as a service account | The same vault |

**No passwords for Snowflake, anywhere.** If a template needs a password field,
something is wrong: stop and say so.

## Ingestion repo (dlt)

`.dlt/secrets.toml.example` (committed) for people:
```toml
[destination.snowflake.credentials]
database = "<DEV_DB from CLAUDE.md>"
host = "<account from CLAUDE.md>"
username = "<your user>"
role = "<developer role>"
warehouse = "<dev warehouse>"
authenticator = "externalbrowser"
```
Services get the same keys as environment variables, injected by the platform:
`DESTINATION__SNOWFLAKE__CREDENTIALS__USERNAME`, `…__PRIVATE_KEY` (and
`…__PRIVATE_KEY_PASSPHRASE` if the key is encrypted). List them in the PR. Never
put their values anywhere in the repo.

## dbt repo

`profiles.yml` (committed, no secrets):
```yaml
dev:
  type: snowflake
  authenticator: externalbrowser
  user: "{{ env_var('SNOWFLAKE_USER') }}"
  # account, role, warehouse, database and schema from CLAUDE.md, via env_var with defaults
prod:
  type: snowflake
  user: "{{ env_var('SNOWFLAKE_SERVICE_USER') }}"
  private_key: "{{ env_var('SNOWFLAKE_PRIVATE_KEY') }}"
  # private_key_passphrase only if the key is encrypted
```

## Airflow

Pods get secrets from the vault through the platform's mechanism (named in
CLAUDE.md, e.g. Kubernetes secrets synced from the vault). The DAG only
references the secret's name, never its value.

## Steps

1. Make sure `.gitignore` covers `.dlt/secrets.toml`, `.env` and `.env.*`.
2. Write or refresh the `.example` file and the env-var list in the README.
3. Tell the person what to fill in locally (SSO needs only their username), and
   which service secrets the platform team must create in the vault.
4. Test with a run, not by opening the secrets file.

If a secret ever reaches git, stop, tell the person, and recommend rotating the
key. Rewriting history is their call.
