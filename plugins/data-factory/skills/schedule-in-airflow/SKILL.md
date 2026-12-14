---
name: schedule-in-airflow
description: Schedule a dlt pipeline and its downstream dbt models as an Airflow DAG (dlt PipelineTasksGroup + dbt build), with secrets from Airflow, retries and freshness alerts. Use when the gold layer should refresh on the team's Airflow instead of Snowflake-native scheduling. Not part of the dltHub harness; added for a dlt + dbt + Airflow stack.
---

# Schedule in Airflow

Follow the repo's existing DAG conventions (folder, naming, owners, tags, pools)
before this template.

```python
# dags/<source>_to_gold.py
import pendulum
from airflow.decorators import dag
from airflow.operators.bash import BashOperator
from dlt.helpers.airflow_helper import PipelineTasksGroup
import dlt

@dag(
    schedule="0 * * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": pendulum.duration(minutes=5)},
    tags=["dlt", "<source>"],
)
def servicenow_to_gold():
    tasks = PipelineTasksGroup(
        "servicenow", use_data_folder=False, wipe_local_data=True
    )
    from pipelines.servicenow_pipeline import make_source  # adapt to repo layout
    pipeline = dlt.pipeline(
        pipeline_name="servicenow",
        destination="snowflake",
        dataset_name="SERVICENOW",
    )
    load = tasks.add_run(
        pipeline, make_source(), decompose="none", trigger_rule="all_done", retries=0
    )

    dbt_build = BashOperator(
        task_id="dbt_build_incident_backlog",
        bash_command="cd /opt/airflow/dbt && dbt build --target prod --select +marts.incident_backlog",
    )
    tasks >> dbt_build

servicenow_to_gold()
```

If the repo uses Astronomer Cosmos for dbt, use a `DbtTaskGroup` instead of BashOperator.

## Secrets

dlt reads the Airflow Variable `dlt_secrets_toml` (a TOML blob) or env vars.
List the required keys in the PR; the platform team sets them. Never put them in the DAG.

## Checks before PR

- `python -c "import dags.<file>"` (or `airflow dags test <dag_id>` locally if available)
- `decompose`: `"none"` for small sources, `"serialize"` / `"parallel"` for many resources
- Make sure the same models aren't also on dynamic tables or a Snowflake task
