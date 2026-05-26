import logging
import os
from datetime import datetime, timedelta
from pathlib import Path

from src.scripts.fetch import (
    fetch_and_save_zeusfsx,
    fetch_and_save_telegram,
    fetch_and_save_unlp,
)
from src.scripts.cleaning import full_clean
from src.scripts.load_stage import load_all_to_stage
from src.scripts.run_sql import run_sql_file

import pandas as pd
from airflow import DAG
from airflow.operators.python import PythonOperator


logger = logging.getLogger(__name__)

DATA_DIR = Path(os.environ.get("DATA_DIR", "/opt/airflow/data"))
RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned_data"
SQL_DIR = Path(os.environ.get("SQL_DIR", "/opt/airflow/sql_queries"))

RAW_DIR.mkdir(parents=True, exist_ok=True)
CLEANED_DIR.mkdir(parents=True, exist_ok=True)

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


def task_fetch_zeusfsx():
    fetch_and_save_zeusfsx(
        output_path=CLEANED_DIR / "zeusfsx_ukrainian-news_cleaned.csv",
        offset=0,
        length=100,
    )


def task_clean_telegram():
    csv_path = RAW_DIR / "TelegramDataset.csv"
    output_path = CLEANED_DIR / "TelegramDataset_cleaned.csv"
    fetch_and_save_telegram(csv_path=csv_path, output_path=output_path)
    df = pd.read_csv(output_path)
    df["content"] = df["content"].astype(str).apply(full_clean)
    df["title"] = df["title"].astype(str).apply(lambda t: full_clean(t, replace_sensitive=True))
    df.to_csv(output_path, index=False)
    logger.info("Telegram cleaned: %d rows", len(df))


def task_clean_zeusfsx():
    output_path = CLEANED_DIR / "zeusfsx_ukrainian-news_cleaned.csv"
    df = pd.read_csv(output_path)
    df["content"] = df["content"].astype(str).apply(full_clean)
    df["title"] = df["title"].astype(str).apply(lambda t: full_clean(t, replace_sensitive=True))
    df.to_csv(output_path, index=False)
    logger.info("Zeusfsx cleaned: %d rows", len(df))


def task_clean_unlp():
    parquet_path = RAW_DIR / "unlp_2025" / "train.parquet"
    output_path = CLEANED_DIR / "unlp_cleaned.csv"
    fetch_and_save_unlp(parquet_path=parquet_path, output_path=output_path)
    df = pd.read_csv(output_path)
    df["content"] = df["content"].astype(str).apply(full_clean)
    df.to_csv(output_path, index=False)
    logger.info("UNLP cleaned: %d rows", len(df))


def task_load_stage():
    load_all_to_stage(CLEANED_DIR)


def task_init_dwh():
    run_sql_file(SQL_DIR / "02_create_dwh.sql")


def task_seed_dimensions():
    run_sql_file(SQL_DIR / "03_seed_dimensions.sql")


def task_stage_to_dwh():
    run_sql_file(SQL_DIR / "04_stage_to_dwh.sql")


with DAG(
    dag_id="ukrainian_news_etl",
    default_args=default_args,
    start_date=datetime(2024, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["etl", "ukrainian-news", "dwh"],
) as dag:

    fetch_zeusfsx = PythonOperator(
        task_id="fetch_zeusfsx",
        python_callable=task_fetch_zeusfsx,
    )

    clean_zeusfsx = PythonOperator(
        task_id="clean_zeusfsx",
        python_callable=task_clean_zeusfsx,
    )

    clean_telegram = PythonOperator(
        task_id="clean_telegram",
        python_callable=task_clean_telegram,
    )

    clean_unlp = PythonOperator(
        task_id="clean_unlp",
        python_callable=task_clean_unlp,
    )

    load_stage = PythonOperator(
        task_id="load_stage",
        python_callable=task_load_stage,
    )

    init_dwh = PythonOperator(
        task_id="init_dwh",
        python_callable=task_init_dwh,
    )

    seed_dimensions = PythonOperator(
        task_id="seed_dimensions",
        python_callable=task_seed_dimensions,
    )

    stage_to_dwh = PythonOperator(
        task_id="stage_to_dwh",
        python_callable=task_stage_to_dwh,
    )

    fetch_zeusfsx >> clean_zeusfsx
    [clean_zeusfsx, clean_telegram, clean_unlp] >> load_stage
    load_stage >> init_dwh >> seed_dimensions >> stage_to_dwh
