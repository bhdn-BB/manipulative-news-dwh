import os
import logging
import requests
import pandas as pd
from pathlib import Path

logger = logging.getLogger(__name__)

HF_BASE = "https://datasets-server.huggingface.co/rows"
WAR_DATE = pd.Timestamp('2022-02-24')

DATASETS = {
    "zeusfsx": "zeusfsx%2Fukrainian-news",
    "itsSHAS": "itsSHAS%2Fclean_ukrainian-news",
    "Zarakun": "Zarakun%2Fukrainian_news",
}


def fetch_hf_rows(dataset_encoded: str, offset: int = 0, length: int = 100) -> list[dict]:
    url = f"{HF_BASE}?dataset={dataset_encoded}&config=default&split=train&offset={offset}&length={length}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json().get("rows", [])


def parse_zeusfsx(rows: list[dict]) -> pd.DataFrame:
    records = [r["row"] for r in rows]
    df = pd.DataFrame(records)
    df = df.rename(columns={
        "url": "source",
        "title": "title",
        "owner": "author",
        "text": "content",
        "datetime": "created_at",
    })
    df["is_war_date"] = (
        pd.to_datetime(df["created_at"], errors="coerce").dt.tz_localize(None) >= WAR_DATE
    ).astype(int)
    df["created_at"] = (
        pd.to_datetime(df["created_at"], errors="coerce")
        .dt.tz_localize(None)
        .dt.strftime("%d.%m.%Y")
    )
    df["source_type"] = "news"
    return df[["source", "title", "content", "author", "created_at", "is_war_date", "source_type"]]


def fetch_and_save_zeusfsx(output_path: Path, offset: int = 0, length: int = 100) -> None:
    logger.info("Fetching zeusfsx dataset...")
    rows = fetch_hf_rows(DATASETS["zeusfsx"], offset=offset, length=length)
    df = parse_zeusfsx(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Saved %d rows to %s", len(df), output_path)


def fetch_and_save_telegram(csv_path: Path, output_path: Path) -> None:
    logger.info("Reading Telegram CSV from %s...", csv_path)
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.lower()

    df = df.rename(columns={"message": "content", "date": "created_at"})
    df["is_war_date"] = (
        pd.to_datetime(df["created_at"], errors="coerce").dt.tz_localize(None) >= WAR_DATE
    ).astype(int)
    df["created_at"] = (
        pd.to_datetime(df["created_at"], errors="coerce")
        .dt.tz_localize(None)
        .dt.strftime("%d.%m.%Y")
    )
    df["source_type"] = "messenger"
    df["source"] = "tg: " + df["author"].fillna("")
    df["title"] = df.get("channel_name", df["author"])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Saved %d rows to %s", len(df), output_path)


def fetch_and_save_unlp(parquet_path: Path, output_path: Path) -> None:
    logger.info("Reading UNLP parquet from %s...", parquet_path)
    df = pd.read_parquet(parquet_path)
    df["source"] = "UNLP 2025"
    df["title"] = "Новини"
    df["source_type"] = "research_group"
    df["is_war_date"] = 1
    df["manipulative"] = df["manipulative"].astype(int)
    df = df.drop(columns=[c for c in ["id", "lang"] if c in df.columns])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Saved %d rows to %s", len(df), output_path)
