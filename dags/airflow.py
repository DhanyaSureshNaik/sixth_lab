from datetime import datetime, timedelta
from airflow import DAG
from airflow import configuration as conf
from airflow.operators.python_operator import PythonOperator
from src.lab import load_data, data_preprocessing, build_save_model, evaluate_model

conf.set("core", "enable_xcom_pickling", "True")

default_args = {
    "owner": "airflow",
    "start_date": datetime(2024, 1, 1),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

dag = DAG(
    "iot_failure_prediction",
    default_args=default_args,
    description="Predict equipment failure from IoT sensor readings using Random Forest",
    schedule_interval=None,
    catchup=False,
    tags=["ml", "iot", "random-forest"],
)

load_data_task = PythonOperator(
    task_id="load_data_task",
    python_callable=load_data,
    dag=dag,
)

data_preprocessing_task = PythonOperator(
    task_id="data_preprocessing_task",
    python_callable=data_preprocessing,
    op_args=[load_data_task.output],
    dag=dag,
)

build_save_model_task = PythonOperator(
    task_id="build_save_model_task",
    python_callable=build_save_model,
    op_args=[data_preprocessing_task.output, "model.sav"],
    dag=dag,
)

evaluate_model_task = PythonOperator(
    task_id="evaluate_model_task",
    python_callable=evaluate_model,
    op_args=["model.sav", build_save_model_task.output],
    dag=dag,
)

load_data_task >> data_preprocessing_task >> build_save_model_task >> evaluate_model_task

if __name__ == "__main__":
    dag.cli()
