-- Lecture 27: Query optimisation II: plans, costs and search
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-27.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. A plan of four tables, and a subquery that PostgreSQL did not unnest
SET max_parallel_workers_per_gather = 0;
-- the classes of the additives in Amul's products: four tables
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT a.additive_class, count(*) AS uses
FROM brand b JOIN product p ON p.brand_key = b.brand_key
JOIN product_additive pa ON pa.code = p.code JOIN additive a ON a.tag = pa.tag
WHERE b.brand_name = 'Amul' GROUP BY 1 ORDER BY 2 DESC;
-- step 3.7 of Lab 3, written with a join: each subgroup's average once
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT p.code, p.food_subgroup, p.sugars
FROM product p JOIN (SELECT food_subgroup, avg(sugars) AS m FROM product GROUP BY 1) g USING (food_subgroup)
WHERE p.sugars > 2 * g.m ORDER BY p.code;
