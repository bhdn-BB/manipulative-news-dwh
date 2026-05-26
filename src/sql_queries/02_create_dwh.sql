CREATE SCHEMA IF NOT EXISTS dwh;

CREATE TABLE IF NOT EXISTS dwh.dim_source (
    id BIGSERIAL PRIMARY KEY,
    source_name TEXT UNIQUE NOT NULL,
    source_type TEXT,
    author TEXT
);

CREATE TABLE IF NOT EXISTS dwh.dim_date (
    id BIGSERIAL PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    year INT,
    month INT,
    day_of_week TEXT,
    is_war_period BOOLEAN
);

CREATE TABLE IF NOT EXISTS dwh.dim_channel (
    id BIGSERIAL PRIMARY KEY,
    channel_username TEXT NOT NULL,
    subscribers_count INT DEFAULT 0,
    start_time TIMESTAMP NOT NULL DEFAULT NOW(),
    end_time TIMESTAMP NULL,
    UNIQUE (channel_username, start_time)
);

CREATE TABLE IF NOT EXISTS dwh.dim_technique (
    id BIGSERIAL PRIMARY KEY,
    technique_name TEXT UNIQUE NOT NULL,
    category TEXT,
    description TEXT,
    example_text TEXT
);

CREATE TABLE IF NOT EXISTS dwh.dim_category (
    id BIGSERIAL PRIMARY KEY,
    category_name TEXT UNIQUE NOT NULL,
    content_type TEXT,
    stage_source TEXT
);

CREATE TABLE IF NOT EXISTS dwh.fact_post (
    id BIGSERIAL PRIMARY KEY,
    dim_source_id BIGINT REFERENCES dwh.dim_source(id),
    dim_technique_id BIGINT REFERENCES dwh.dim_technique(id),
    dim_date_id BIGINT REFERENCES dwh.dim_date(id),
    dim_channel_id BIGINT REFERENCES dwh.dim_channel(id),
    dim_category_id BIGINT REFERENCES dwh.dim_category(id),
    is_manipulative BOOLEAN,
    views_count INT,
    trigger_words_count INT,
    channel_participants INT,
    post_title TEXT,
    post_content TEXT,
    stage_table TEXT NOT NULL,
    stage_row_id TEXT NOT NULL,
    parsed_at TIMESTAMP,
    edited_at TIMESTAMP,
    UNIQUE (stage_table, stage_row_id)
);

CREATE INDEX IF NOT EXISTS idx_fact_source ON dwh.fact_post(dim_source_id);
CREATE INDEX IF NOT EXISTS idx_fact_date ON dwh.fact_post(dim_date_id);
CREATE INDEX IF NOT EXISTS idx_fact_channel ON dwh.fact_post(dim_channel_id);
CREATE INDEX IF NOT EXISTS idx_fact_category ON dwh.fact_post(dim_category_id);
CREATE INDEX IF NOT EXISTS idx_fact_technique ON dwh.fact_post(dim_technique_id);
CREATE INDEX IF NOT EXISTS idx_fact_manip ON dwh.fact_post(is_manipulative);
CREATE INDEX IF NOT EXISTS idx_fact_stage ON dwh.fact_post(stage_table, stage_row_id);
CREATE INDEX IF NOT EXISTS idx_channel_current ON dwh.dim_channel(channel_username) WHERE end_time IS NULL;
