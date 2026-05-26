SET datestyle = 'ISO, DMY';

INSERT INTO dwh.dim_source (source_name, source_type, author)
SELECT DISTINCT source, source_type, author FROM stage.telegram
UNION
SELECT DISTINCT source, source_type, author FROM stage.zeusfsx
UNION
SELECT DISTINCT source, source_type, NULL FROM stage.unlp
ON CONFLICT (source_name) DO UPDATE SET
    source_type = COALESCE(EXCLUDED.source_type, dwh.dim_source.source_type),
    author = COALESCE(EXCLUDED.author, dwh.dim_source.author);

UPDATE dwh.dim_channel ch
SET end_time = NOW()
FROM (
    SELECT author AS channel_username, MAX(channel_participants_count) AS new_subscribers
    FROM stage.telegram
    WHERE author IS NOT NULL AND author <> ''
    GROUP BY author
) incoming
WHERE ch.channel_username = incoming.channel_username
    AND ch.end_time IS NULL
    AND ch.subscribers_count <> incoming.new_subscribers;

INSERT INTO dwh.dim_channel (channel_username, subscribers_count, start_time, end_time)
SELECT incoming.channel_username, incoming.new_subscribers, NOW(), NULL
FROM (
    SELECT author AS channel_username, MAX(channel_participants_count) AS new_subscribers
    FROM stage.telegram
    WHERE author IS NOT NULL AND author <> ''
    GROUP BY author
) incoming
WHERE NOT EXISTS (
    SELECT 1 FROM dwh.dim_channel ch
    WHERE ch.channel_username = incoming.channel_username AND ch.end_time IS NULL
);

INSERT INTO dwh.dim_date (full_date, year, month, day_of_week, is_war_period)
SELECT DISTINCT
    created_at::date,
    EXTRACT(YEAR FROM created_at::date)::INT,
    EXTRACT(MONTH FROM created_at::date)::INT,
    TO_CHAR(created_at::date, 'Day'),
    (is_war_date = 1)
FROM stage.telegram WHERE created_at IS NOT NULL
UNION
SELECT DISTINCT
    created_at::date,
    EXTRACT(YEAR FROM created_at::date)::INT,
    EXTRACT(MONTH FROM created_at::date)::INT,
    TO_CHAR(created_at::date, 'Day'),
    (is_war_date = 1)
FROM stage.zeusfsx WHERE created_at IS NOT NULL
ON CONFLICT (full_date) DO NOTHING;

INSERT INTO dwh.fact_post (
    dim_source_id, dim_date_id, dim_channel_id, dim_category_id,
    is_manipulative, views_count, channel_participants,
    post_title, post_content,
    stage_table, stage_row_id, parsed_at, edited_at
)
SELECT
    s.id, d.id, ch.id, cat.id,
    NULL::boolean,
    stg.views_count,
    stg.channel_participants_count,
    stg.title,
    stg.content,
    'telegram',
    stg.id::text,
    stg.parsed_at::timestamp,
    stg.edit_at::timestamp
FROM stage.telegram stg
JOIN dwh.dim_source s ON s.source_name = stg.source
LEFT JOIN dwh.dim_date d ON d.full_date = stg.created_at::date
LEFT JOIN dwh.dim_channel ch ON ch.channel_username = stg.author AND ch.end_time IS NULL
JOIN dwh.dim_category cat ON cat.stage_source = 'telegram'
ON CONFLICT (stage_table, stage_row_id) DO NOTHING;

INSERT INTO dwh.fact_post (
    dim_source_id, dim_date_id, dim_category_id,
    is_manipulative, post_title, post_content,
    stage_table, stage_row_id
)
SELECT
    s.id, d.id, cat.id,
    NULL::boolean,
    stg.title,
    stg.content,
    'zeusfsx',
    stg.id::text
FROM stage.zeusfsx stg
JOIN dwh.dim_source s ON s.source_name = stg.source
LEFT JOIN dwh.dim_date d ON d.full_date = stg.created_at::date
JOIN dwh.dim_category cat ON cat.stage_source = 'zeusfsx'
ON CONFLICT (stage_table, stage_row_id) DO NOTHING;

INSERT INTO dwh.fact_post (
    dim_source_id, dim_category_id, dim_technique_id,
    is_manipulative, trigger_words_count,
    post_title, post_content,
    stage_table, stage_row_id
)
SELECT
    s.id, cat.id, t.id,
    (stg.manipulative = 1),
    CASE
        WHEN stg.trigger_words IS NULL OR stg.trigger_words = '' THEN 0
        ELSE LENGTH(stg.trigger_words) - LENGTH(REPLACE(stg.trigger_words, ',', '')) + 1
    END,
    stg.title,
    stg.content,
    'unlp',
    stg.id::text
FROM stage.unlp stg
JOIN dwh.dim_source s ON s.source_name = stg.source
JOIN dwh.dim_category cat ON cat.stage_source = 'unlp'
LEFT JOIN dwh.dim_technique t ON stg.techniques ILIKE '%' || t.technique_name || '%'
ON CONFLICT (stage_table, stage_row_id) DO NOTHING;
