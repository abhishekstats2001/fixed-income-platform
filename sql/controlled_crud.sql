-- PostgreSQL lesson: synthetic records in a session-local temporary table only.
-- Run through scripts/verify_sql_exercises.py to check results and rollback.
-- Real observations and immutable source versions are never UPDATEd/DELETEd.
-- name: create
CREATE TEMPORARY TABLE fi_sql_lesson (
    id INTEGER PRIMARY KEY,
    tenor_months INTEGER NOT NULL,
    observed_on DATE NOT NULL,
    rate NUMERIC(8,6) NOT NULL
) ON COMMIT DROP;
-- name: insert
INSERT INTO fi_sql_lesson (id, tenor_months, observed_on, rate) VALUES
    (1, 24, '2025-01-02', 0.040000),
    (2, 24, '2025-01-03', 0.500000),
    (3, 120, '2025-01-03', 0.045000),
    (4, 120, '2025-01-03', 0.045000);
-- name: update
UPDATE fi_sql_lesson SET rate = :corrected_rate
WHERE id = :record_id AND rate = :expected_old_rate
RETURNING id, rate;
-- name: delete
DELETE FROM fi_sql_lesson AS duplicate
WHERE EXISTS (
    SELECT 1 FROM fi_sql_lesson AS original
    WHERE original.id < duplicate.id
      AND original.tenor_months = duplicate.tenor_months
      AND original.observed_on = duplicate.observed_on
      AND original.rate = duplicate.rate
)
RETURNING id;
-- name: select
SELECT id, tenor_months, observed_on, rate FROM fi_sql_lesson ORDER BY id;
-- name: subquery
SELECT q.tenor_months, q.observed_on, q.rate
FROM fi_sql_lesson AS q
WHERE q.observed_on = (
    SELECT MAX(history.observed_on) FROM fi_sql_lesson AS history
    WHERE history.tenor_months = q.tenor_months
)
ORDER BY q.tenor_months;
