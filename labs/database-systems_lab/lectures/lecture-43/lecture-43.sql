-- Lecture 43: Features, splits and leakage
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-43.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Four features of daily sales: two honest, two that leak
CREATE TABLE demo.daily AS
SELECT store_id, day, sum(qty)::int AS units FROM shop.sale GROUP BY store_id, day;
CREATE VIEW demo.train AS
SELECT store_id, day, units AS y,
       lag(units, 7) OVER w AS same_day_last_week,
       avg(units) OVER (w ROWS BETWEEN 7 PRECEDING AND 1 PRECEDING) AS past_week,
       avg(units) OVER (w ROWS BETWEEN 3 PRECEDING AND 3 FOLLOWING) AS centred_week,
       units - lag(units) OVER w AS change_since_yesterday
FROM demo.daily
WINDOW w AS (PARTITION BY store_id ORDER BY day);
-- correlation of each feature with the target, over all stores together
SELECT round(corr(y, same_day_last_week)::numeric, 3) AS last_week,
       round(corr(y, past_week)::numeric, 3) AS past_week,
       round(corr(y, centred_week)::numeric, 3) AS centred_week,
       round(corr(y, change_since_yesterday)::numeric, 3) AS change
FROM demo.train WHERE day >= DATE '2025-01-08';
-- the same within each store, then averaged over the stores
SELECT round(avg(c1)::numeric, 3) AS last_week, round(avg(c2)::numeric, 3) AS past_week,
       round(avg(c3)::numeric, 3) AS centred_week, round(avg(c4)::numeric, 3) AS change
FROM (SELECT store_id, corr(y, same_day_last_week) AS c1, corr(y, past_week) AS c2,
             corr(y, centred_week) AS c3, corr(y, change_since_yesterday) AS c4
      FROM demo.train WHERE day >= DATE '2025-01-08' GROUP BY store_id) AS per_store;

-- 2. Query
SELECT e.code, e.t, e.label, h.price_paise
FROM examples AS e
LEFT JOIN LATERAL (SELECT price_paise FROM price_history AS h
                   WHERE h.code = e.code AND h.valid_from <= e.t
                   ORDER BY h.valid_from DESC LIMIT 1) AS h ON true;
