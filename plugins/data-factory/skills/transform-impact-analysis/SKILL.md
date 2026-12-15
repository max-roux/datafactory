---
name: transform-impact-analysis
description: Work out what a dbt change breaks or affects before the PR - modified models and everything downstream, contracted (published) models with breaking changes, exposures and other teams' consumers - and write an impact report for the PR. Use for every dbt change, and before approving a change to a published mart.
---

# Impact analysis (dbt repo)

Output: a short **impact report** pasted into the PR. A reviewer should be able to
decide from it alone whether a person outside the team has to be told.

## 1. What changed

If `prod_manifest` is set (CLAUDE.md), download it to `prod-state/`, then:
```bash
dbt ls --select state:modified --state prod-state --resource-type model
dbt ls --select state:modified+ --state prod-state            # everything downstream
```
If it's `UNKNOWN`: list the changed model files with
`git diff --name-only origin/main...HEAD -- models/`, then
`dbt ls --select <model>+` for each one. Say in the report that this method
misses changes made only through macros or vars.

## 2. Classify each affected model

| Class | How to tell | What it means |
|---|---|---|
| **Breaking: contracted** | Model has `contract: {enforced: true}`, and a column was removed or renamed or its type changed | Consumers break. Needs a new model version, or the owner's sign-off and a notice to consumers |
| **Breaking: grain** | The primary key or the meaning of a row changed | Numbers change everywhere downstream. Needs the numbers gate |
| **Values change** | Logic changed, columns the same | Reconcile before and after on the dev schema vs prod |
| **Rebuild only** | Downstream, unchanged logic | Note it, nothing to do |

dbt itself refuses some breaking contract changes when comparing against
`prod-state`. Treat that error as a finding, never something to work around.

## 3. Who consumes it

- **Exposures**: `dbt ls --select +exposure:*` intersected with the affected models.
- **Other teams**: the published marts in the affected set. With the read-only
  role, and only if it has the privilege, check recent readers:
  ```sql
  SELECT DISTINCT ah.user_name, obj.value:"objectName"::string AS object_name
  FROM snowflake.account_usage.access_history ah,
       LATERAL FLATTEN(ah.base_objects_accessed) obj
  WHERE obj.value:"objectName"::string ILIKE '<PROD_DB>.<SCHEMA>.<MART>%'
    AND ah.query_start_time > DATEADD(day, -30, CURRENT_TIMESTAMP());
  ```
  If the role lacks access, say so and list exposures only.

## 4. Report

```
Impact: 3 models changed, 7 downstream
BREAKING (contracted): mart_portfolio.portfolio_id  NUMBER(38,0) → VARCHAR   owners to notify: <team>
VALUES CHANGE: fct_holdings (weighting rule)        reconcile: see below
Rebuild only: 4 models
Consumers: exposure trading_broker_check; ACCESS_HISTORY: 2 service users (last 30 days)
```
If anything is breaking, or the values change on a published mart, the PR needs
the numbers gate (and the consumers told) before merge.
