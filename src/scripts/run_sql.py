import logging
import os
from pathlib import Path

from sqlalchemy import create_engine, text

logger = logging.getLogger(__name__)

DATABASE_URL = (
    f"postgresql://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
    f"@{os.environ['POSTGRES_HOST']}:{os.environ['POSTGRES_PORT']}/{os.environ['POSTGRES_DB']}"
)


def run_sql_file(sql_path: Path) -> None:
    engine = create_engine(DATABASE_URL)
    sql = sql_path.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.execute(text(sql))
    logger.info("Executed: %s", sql_path.name)
