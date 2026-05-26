INSERT INTO dwh.dim_technique (technique_name, category, description, example_text) VALUES
(
    'Loaded Language', 'Emotional',
    'The use of words and phrases with a strong emotional connotation to influence the audience.',
    'Военкомы продолжают паковать украинцев в микроавтобусы...'
),
(
    'Glittering Generalities', 'Emotional',
    'Exploitation of positive attitude towards abstract concepts like justice, freedom, patriotism.',
    'Дорогі українці! Сьогодні ми всі – єдині, як ніколи...'
),
(
    'Euphoria', 'Emotional',
    'Using an event that causes euphoria to boost morale and mobilize the population.',
    'Наши влупили на 3 направлениях... Разгромили батальонно-тактическую группу врага в ноль.'
),
(
    'Appeal to Fear', 'Fear',
    'The misuse of fear to support a particular proposal and pressure compliance.',
    'УКРАЇНЦІВ ЗМУСЯТЬ СТАТИ НА ОБЛІК ЗА КОРДОНОМ?...'
),
(
    'FUD (Fear, Uncertainty, Doubt)', 'Fear',
    'Presenting information in a way that sows uncertainty and doubt, causing fear.',
    'Был ли он там или не был, никто особо не узнает...'
),
(
    'Bandwagon', 'Social',
    'An attempt to persuade the audience to join because others are doing the same thing.',
    'В Германии набирает тренд санкционный скептицизм...'
),
(
    'Thought-Terminating Cliché', 'Cognitive',
    'Commonly used phrases that block critical thinking by providing simplistic responses.',
    'Все не так однозначно. Де ви були вісім років?'
),
(
    'Whataboutism', 'Logic',
    'Discrediting the opponent by accusing them of hypocrisy without refuting their arguments.',
    'Такая же ситуация была в Одессе... Это тоже преступление, только ВСУ? Или это другое…'
),
(
    'Cherry Picking', 'Logic',
    'Selective use of data that support a hypothesis while ignoring counterarguments.',
    'К примеру западная Украина срывает все мобилизационные процессы...'
),
(
    'Straw Man', 'Logic',
    'Distorting the opponent position by replacing it with a weaker one and refuting it instead.',
    'Чему наших детей будет обучать организация по защите прав ЛГБТК+...'
)
ON CONFLICT (technique_name) DO NOTHING;

INSERT INTO dwh.dim_category (category_name, content_type, stage_source) VALUES
('Social News', 'Short Message', 'telegram'),
('Web Publication', 'Article', 'zeusfsx'),
('Research Sample', 'Annotated Case', 'unlp')
ON CONFLICT (category_name) DO NOTHING;
