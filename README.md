# Ukrainian News DWH

ETL pipeline for Ukrainian news data from HuggingFace datasets into a star-schema Data Warehouse, orchestrated by Apache Airflow.


## Designed data diagrams

### Stage zone diagram
![stage_zone.png](assets/stage_zone.png) <br>

### ER diagram
![er.png](assets/er.png)

## Architecture

```
HuggingFace API / CSV / Parquet
        │
        ▼
   [fetch.py]  ── raw data ──▶  data/raw/
        │
        ▼
  [cleaning.py] ── cleaned ──▶  data/cleaned_data/
        │
        ▼
  [load_stage.py] ──────────▶  stage.telegram / stage.zeusfsx / stage.unlp
        │
        ▼
  [04_stage_to_dwh.sql] ────▶  dwh.fact_post + dwh.dim_*
```

**DAG flow:**
```
fetch_zeusfsx ──▶ clean_zeusfsx ──┐
                                   ├──▶ load_stage ──▶ init_dwh ──▶ seed_dimensions ──▶ stage_to_dwh
clean_telegram ────────────────────┤
clean_unlp ────────────────────────┘
```

## Project structure

```
ukrainian_news_dwh/
├── dags/
│   └── ukrainian_news_etl.py      # Airflow DAG
├── scripts/
│   ├── cleaning.py                # Text cleaning functions
│   ├── fetch.py                   # Fetch & parse raw data
│   ├── load_stage.py              # CSV → stage schema
│   └── run_sql.py                 # Execute SQL files
├── sql_queries/
│   ├── 01_create_stage.sql        # Stage schema DDL
│   ├── 02_create_dwh.sql          # DWH schema DDL
│   ├── 03_seed_dimensions.sql     # Seed dim_technique & dim_category
│   └── 04_stage_to_dwh.sql        # Stage → DWH load
├── data/
│   ├── raw/                       # Raw source files (gitignored)
│   └── cleaned_data/              # Cleaned CSVs (gitignored)
├── logs/                          # Airflow logs (gitignored)
├── plugins/                       # Airflow plugins
├── .env                           # Credentials (gitignored)
├── .env.example                   # Credentials template
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Quick start

### 1. Clone and configure

```bash
git clone https://github.com/bhdn-BB/manipulative-news-dwh.git
cd ukrainian_news_dwh
cp .env.example .env
# Edit .env — change passwords and Fernet key
```

Generate a new Fernet key:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 2. Place raw data files

```
data/raw/TelegramDataset.csv
data/raw/unlp_2025/train.parquet
```

Zeusfsx is fetched automatically from HuggingFace API.

### 3. Start all services

```bash
docker compose up -d
```

Wait ~60 seconds for `airflow-init` to finish, then open:
- Airflow UI: http://localhost:8080 (admin / admin)
- PostgreSQL DWH: localhost:5420

### 4. Trigger the DAG

In Airflow UI, enable and trigger `ukrainian_news_etl`, or via CLI:
```bash
docker exec airflow_scheduler airflow dags trigger ukrainian_news_etl
```

## Data sources

| Source | Type | Dataset |
|--------|------|---------|
| zeusfsx | Web news articles | `zeusfsx/ukrainian-news` on HuggingFace |
| Telegram | Messenger posts | Local CSV |
| UNLP 2025 | Annotated propaganda corpus | Local Parquet |

## SQL query files

| File | Purpose |
|------|---------|
| `01_create_stage.sql` | Create stage schema and tables |
| `02_create_dwh.sql` | Create DWH star schema |
| `03_seed_dimensions.sql` | Insert propaganda techniques & categories |
| `04_stage_to_dwh.sql` | Load from stage into fact & dim tables |
