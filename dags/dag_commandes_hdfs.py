"""
DAGs Airflow :
 1) commandes_2min : ajoute une commande dans HDFS toutes les 2 minutes
 2) relance_5min   : relance le job puis vérifie HDFS toutes les 5 minutes
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from ajout_commandes import ajouter_commande, relancer_job, verifier_hdfs

default_args = {
    "owner": "fz",
    "retries": 2,
    "retry_delay": timedelta(seconds=30),
}

with DAG(
    dag_id="commandes_2min",
    default_args=default_args,
    start_date=datetime(2026, 11, 1),
    schedule="*/2 * * * *",
    catchup=False,
    max_active_runs=1,
    tags=["hdfs", "tp"],
) as dag_ajout:
    PythonOperator(task_id="ajouter_commande", python_callable=ajouter_commande)

with DAG(
    dag_id="relance_5min",
    default_args=default_args,
    start_date=datetime(2026, 11, 1),
    schedule="*/5 * * * *",
    catchup=False,
    max_active_runs=1,
    tags=["hdfs", "tp"],
) as dag_relance:
    t_relance = PythonOperator(task_id="relancer_job", python_callable=relancer_job)
    t_verif = PythonOperator(task_id="verifier_hdfs", python_callable=verifier_hdfs)
    t_relance >> t_verif
