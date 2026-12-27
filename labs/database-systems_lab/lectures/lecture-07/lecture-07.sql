-- Lecture 7: Grouping, aggregation and NULLs
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-07.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Three counts that add up, and groups
SELECT count(*) FILTER (WHERE sugars > 10)       AS above,
       count(*) FILTER (WHERE NOT (sugars > 10)) AS not_above,
       count(*) FILTER (WHERE sugars IS NULL)    AS unknown,
       count(*)                                  AS total
FROM product;
-- the brands with at least 100 products: how many have a NOVA group, and the share of NOVA 4 among those
SELECT b.brand_name, count(*) AS products, count(p.nova_group) AS nova_given,
       round(avg(CASE WHEN p.nova_group = 4 THEN 1.0 ELSE 0.0 END)
             FILTER (WHERE p.nova_group IS NOT NULL), 3) AS nova4_share
FROM product p JOIN brand b USING (brand_key)
GROUP BY b.brand_key, b.brand_name
HAVING count(*) >= 100
ORDER BY products DESC;
