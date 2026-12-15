---
name: platform-schedule-in-airflow
description: Schedule ingestion and dbt as two Airflow DAGs in the ingestion/orchestration repo - an ingestion DAG running the ingestion image as a Kubernetes pod and marking its raw data updated (Dataset), and a dbt DAG that waits for that Dataset and runs the dbt repo's image for the domain. Use when a pipeline or model needs to run on a schedule.
---

# Schedule in Airflow

DAGs live in the **ingestion/orchestration repo** of the domain. Read
`## Platform → Orchestration` in CLAUDE.md for the Airflow version, image registry
and DAG folder. Follow the repo's existing DAG conventions (owners, tags, pools,
retries, alerting) over this template.

## Shape: two DAGs, joined by a Dataset

```
ingest_<source>  (schedule: cron)  ──outlet──▶  Dataset("snowflake://<PROD_DB>/<SOURCE>_RAW")
dbt_<domain>     (schedule: [that Dataset, …])  runs: dbt build --select <domain folder>+ --target prod
```

This keeps loading and transforming separately owned and separately retriable,
and a failed load never starts a dbt run on half-loaded data.

## Template (Airflow 2.10, `Dataset`)

```python
import pendulum
from airflow import DAG, Dataset
from airflow.providers.cncf.kubernetes.operators.pod import KubernetesPodOperator

RAW = Dataset("snowflake://<PROD_DB>/<SOURCE>_RAW")
REGISTRY = "<image_registry from CLAUDE.md>"
DEFAULTS = {"retries": 2, "retry_delay": pendulum.duration(minutes=5)}

with DAG("ingest_<source>", schedule="0 5 * * *", start_date=pendulum.datetime(2026, 1, 1, tz="Europe/Copenhagen"),
         catchup=False, max_active_runs=1, default_args=DEFAULTS, tags=["ingestion", "<domain>"]):
    KubernetesPodOperator(
        task_id="load",
        image=f"{REGISTRY}/<domain>-ingestion:<pinned tag>",
        cmds=["python", "-m", "pipelines.<source>.pipeline"],
        env_vars={"DLT_DESTINATION": "snowflake", "DLT_DATASET": "<SOURCE>_RAW"},
        # service credentials come from the platform's vault-backed secrets: see platform-setup-secrets
        outlets=[RAW],
    )

with DAG("dbt_<domain>", schedule=[RAW], start_date=pendulum.datetime(2026, 1, 1, tz="Europe/Copenhagen"),
         catchup=False, max_active_runs=1, default_args=DEFAULTS, tags=["dbt", "<domain>"]):
    KubernetesPodOperator(
        task_id="dbt_build",
        image=f"{REGISTRY}/<domain>-dbt:<pinned tag>",
        cmds=["dbt", "build", "--target", "prod", "--select", "<domain folder>+"],
    )
```

The pod running dbt should upload `target/manifest.json` after a successful build
to the location named in `prod_manifest`, so slim CI in the dbt repo has fresh
prod state. Agree that location with the platform team. Until then,
`prod_manifest` stays `UNKNOWN`.

**Airflow 3:** `Dataset` is renamed `Asset` (`from airflow.sdk import Asset`), and
`outlets` and `schedule` accept `Asset`. If `airflow_version` is `UNKNOWN`, keep
the 2.10 form and say so in the PR.

## Images

- One image per repo, built by CI on merge and tagged with the git sha. DAGs pin
  the tag, never `latest`.
- Python packages come from the Artifactory mirror at build time. Nothing is
  downloaded at run time.

## Checks before the PR

- The DAG parses: `python -c "import <dag module>"`, or `airflow dags test` if
  available locally.
- `max_active_runs=1` on both DAGs. Retries on the load only where the source is
  idempotent (dlt merge is).
- The same models are not also scheduled anywhere else.
