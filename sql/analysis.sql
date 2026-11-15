-- Bind :dataset_id with SQLAlchemy, or replace with one explicitly selected
-- dataset ID in your SQL client. Never aggregate different vintages together.

-- 1. Coverage and missing values by tenor (JOIN, GROUP BY).
SELECT s.tenor_months, COUNT(*) AS observations,
       SUM(CASE WHEN o.rate IS NULL THEN 1 ELSE 0 END) AS unusable_observations,
       MIN(o.observed_on) AS first_date, MAX(o.observed_on) AS last_date
FROM observations o
INNER JOIN market_series s ON o.series_id = s.series_id
WHERE o.dataset_id = :dataset_id
GROUP BY s.tenor_months
ORDER BY s.tenor_months;

-- 2. Changes between available observations (CTE, LAG, unit conversion).
-- If the previous value is NULL, change remains NULL; do not bridge data gaps.
WITH changes AS (
  SELECT o.observed_on, s.tenor_months, o.rate,
         LAG(o.rate) OVER (PARTITION BY o.series_id ORDER BY o.observed_on) AS prior_rate
  FROM observations o
  JOIN market_series s ON s.series_id = o.series_id
  WHERE o.dataset_id = :dataset_id
)
SELECT observed_on, tenor_months, rate, (rate - prior_rate) * 10000 AS change_bps
FROM changes
ORDER BY observed_on, tenor_months;

-- 3. Tenors with findings (LEFT JOIN, HAVING).
SELECT s.tenor_months, COUNT(q.finding_number) AS finding_count
FROM market_series s
JOIN dataset_versions d ON d.source_id = s.source_id AND d.dataset_id = :dataset_id
LEFT JOIN quality_findings q ON q.dataset_id = d.dataset_id AND q.tenor_months = s.tenor_months
GROUP BY s.tenor_months
HAVING COUNT(q.finding_number) > 0
ORDER BY s.tenor_months;

-- 4. Five-observation trailing mean, requiring five usable values.
WITH trailing_window AS (
 SELECT observed_on, series_id,
        COUNT(rate) OVER (PARTITION BY series_id ORDER BY observed_on ROWS BETWEEN 4 PRECEDING AND CURRENT ROW) AS n,
        AVG(rate) OVER (PARTITION BY series_id ORDER BY observed_on ROWS BETWEEN 4 PRECEDING AND CURRENT ROW) AS mean_rate
 FROM observations WHERE dataset_id = :dataset_id
)
SELECT observed_on, series_id, mean_rate FROM trailing_window WHERE n = 5;

-- PostgreSQL performance exercise: prefix a selected query with EXPLAIN
-- (ANALYZE, BUFFERS). Review actual row counts before adding further indexes.
