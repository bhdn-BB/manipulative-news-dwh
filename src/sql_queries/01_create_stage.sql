CREATE SCHEMA IF NOT EXISTS stage;

CREATE TABLE IF NOT EXISTS stage.zeusfsx (
    id BIGSERIAL PRIMARY KEY,
    source TEXT,
    title TEXT,
    content TEXT,
    author TEXT,
    created_at TEXT,
    is_war_date INT,
    source_type TEXT
);

CREATE TABLE IF NOT EXISTS stage.telegram (
    id BIGSERIAL PRIMARY KEY,
    content TEXT,
    views_count INT,
    created_at TEXT,
    edit_at TEXT,
    parsed_at TEXT,
    channel_participants_count INT,
    source TEXT,
    title TEXT,
    author TEXT,
    source_type TEXT,
    is_war_date INT
);

CREATE TABLE IF NOT EXISTS stage.unlp (
    id BIGSERIAL PRIMARY KEY,
    content TEXT,
    manipulative INT,
    techniques TEXT,
    trigger_words TEXT,
    source TEXT,
    title TEXT,
    source_type TEXT,
    is_war_date INT
);
