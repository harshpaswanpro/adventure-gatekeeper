-- name: checks
SELECT 'repeated id' AS problem, count(*) - count(DISTINCT id) AS rows FROM raw
UNION ALL SELECT 'no title, destination or activity', count(*) FROM raw WHERE coalesce(trim(title), '') = '' OR destination IS NULL OR activity_type IS NULL
UNION ALL SELECT 'rating outside 1 to 5', count(*) FROM raw WHERE rating NOT BETWEEN 1 AND 5
UNION ALL SELECT 'rating without reviews, or the reverse', count(*) FROM raw WHERE (rating IS NULL) <> (reviews IS NULL)
UNION ALL SELECT 'minimum age missing or below 0', count(*) FROM raw WHERE min_age IS NULL OR min_age < 0
UNION ALL SELECT 'weight limit of 0 or less', count(*) FROM raw WHERE weight_limit_kg <= 0
UNION ALL SELECT 'kg and lb more than 3 lb apart', count(*) FROM raw WHERE abs(weight_limit_kg * 2.20462 - weight_limit_lbs) > 3

-- name: clean
SELECT id, trim(regexp_replace(title, '\s+', ' ', 'g')) AS title, destination AS place, activity_type AS activity,
       CASE WHEN min_age BETWEEN 1 AND $oldest THEN min_age END AS min_age,
       weight_limit_kg AS max_kg, pregnancy_ok AS expecting_ok, rating, coalesce(reviews, 0) AS reviews
FROM raw
ORDER BY reviews DESC, id

-- name: activities
SELECT activity, count(*) AS tours, count(min_age) AS with_age, count(max_kg) AS with_kg, count(expecting_ok) AS with_expecting,
       median(min_age) AS usual_age, median(max_kg) AS usual_kg, min(max_kg) AS lowest_kg, max(max_kg) AS highest_kg
FROM tours GROUP BY activity ORDER BY tours DESC, activity
