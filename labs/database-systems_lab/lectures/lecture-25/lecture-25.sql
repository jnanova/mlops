-- Lecture 25: Join algorithms and aggregation
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-25.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Three joins, three methods
SET max_parallel_workers_per_gather = 0;
-- 33 products whose name contains "marie gold", and their additives: an index nested loop
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT p.product_name, a.tag FROM product p JOIN product_additive a ON a.code = p.code
WHERE p.product_name ILIKE '%marie gold%';
-- every product with its ingredients, in order of code: both indexes give that order, so a merge join
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT p.code, i.ingredient FROM product p JOIN ingredient i ON i.code = p.code ORDER BY p.code;
-- the made-up sales of ultra-processed products: a hash join, products hashed; then with very little memory
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT count(*) FROM shop.sale s JOIN product p ON p.code = s.code WHERE p.nova_group = 4;
SET work_mem = '64kB';
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT count(*) FROM shop.sale s JOIN product p ON p.code = s.code WHERE p.nova_group = 4;
