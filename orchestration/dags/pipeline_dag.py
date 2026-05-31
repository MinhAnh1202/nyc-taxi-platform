import sys

sys.path.insert(0, "/opt/airflow/project")

from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta

from ingestion.ingest import run_ingestion
from transformations.clean import run_clean
from transformations.join import run_join
from transformations.aggregate import run_aggregate
from quality.checks import run_quality_checks

default_args = {
    "retries": 2,
    "retry_delay": timedelta(minutes=3),
}

with DAG(
    dag_id="nyc_taxi_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule_interval="@monthly",
    catchup=False,
    default_args=default_args,
    tags=["nyc", "taxi"],
) as dag:

    t1 = PythonOperator(
        task_id="ingest",
        python_callable=run_ingestion,
    )
    t2 = PythonOperator(
        task_id="clean",
        python_callable=run_clean,
    )
    t3 = PythonOperator(
        task_id="join",
        python_callable=run_join,
    )
    t4 = PythonOperator(
        task_id="aggregate",
        python_callable=run_aggregate,
    )
    t5 = PythonOperator(
        task_id="quality_checks",
        python_callable=run_quality_checks,
    )

    t1 >> t2 >> t3 >> t4 >> t5
