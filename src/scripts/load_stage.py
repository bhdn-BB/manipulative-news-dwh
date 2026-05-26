import logging
import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)

DATABASE_URL = (
    f"postgresql://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
    f"@{os.environ['POSTGRES_HOST']}:{os.environ['POSTGRES_PORT']}/{os.environ['POSTGRES_DB']}"
)


def get_engine():
    return create_engine(DATABASE_URL)


def init_stage_schema(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS stage;"))
    logger.info("Schema 'stage' is ready.")


def upload_csv_to_stage(engine, table_name: str, file_path: Path) -> None:
    if not file_path.exists():
        logger.warning("File not found, skipping: %s", file_path)
        return
    logger.info("Reading %s...", file_path.name)
    df = pd.read_csv(file_path)
    df.columns = df.columns.str.lower()
    logger.info("Uploading %d rows to stage.%s...", len(df), table_name)
    df.to_sql(
        name=table_name,
        con=engine,
        schema="stage",
        if_exists="replace",
        index=True,
        index_label="id",
        method="multi",
        chunksize=1000,
    )
    logger.info("Done: stage.%s", table_name)


def load_all_to_stage(cleaned_data_dir: Path) -> None:
    engine = get_engine()
    init_stage_schema(engine)
    tables = {
        "telegram": cleaned_data_dir / "TelegramDataset_cleaned.csv",
        "zeusfsx": cleaned_data_dir / "zeusfsx_ukrainian-news_cleaned.csv",
        "unlp": cleaned_data_dir / "unlp_cleaned.csv",
    }
    for table_name, file_path in tables.items():
        upload_csv_to_stage(engine, table_name, file_path)
    logger.info("All tables uploaded to stage.")
