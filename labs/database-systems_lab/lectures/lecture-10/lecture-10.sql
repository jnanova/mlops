-- Lecture 10: Window functions
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-10.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Query
SELECT * FROM (SELECT food_group, product_name, protein,
                      row_number() OVER (PARTITION BY food_group ORDER BY protein DESC, code) AS pos
               FROM product WHERE food_group IS NOT NULL) AS r
WHERE pos <= 3;

-- 2. The default frame, and a moving average
-- the default frame includes the peers of the current row; ROWS does not
SELECT v, sum(v) OVER (ORDER BY v)                          AS default_frame,
          sum(v) OVER (ORDER BY v ROWS UNBOUNDED PRECEDING) AS rows_frame,
          rank() OVER (ORDER BY v)                          AS rank
FROM (VALUES (1), (2), (2), (3)) AS t(v);
-- products added to Open Food Facts each year: a moving average of three years, and the value of the year before
SELECT year, added,
       round(avg(added) OVER (ORDER BY year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS avg_3y,
       lag(added) OVER (ORDER BY year)                                                     AS year_before
FROM (SELECT extract(year FROM created)::int AS year, count(*) AS added FROM product GROUP BY 1) AS y
ORDER BY year DESC
LIMIT 5;
