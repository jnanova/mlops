-- Lecture 26: Query optimisation I: equivalences and estimates
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-26.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. What the planner knows, and what it guesses
-- what ANALYZE keeps about food_group
SELECT round(null_frac::numeric, 3) AS null_frac, n_distinct,
       (most_common_vals::text::text[])[1:3] AS commonest,
       (SELECT array_agg(round(f::numeric, 3)) FROM unnest(most_common_freqs[1:3]) AS f) AS freqs
FROM pg_stats WHERE schemaname = 'food' AND tablename = 'product' AND attname = 'food_group';
-- a copy of product to experiment on: the estimate (rows=) against the truth (actual rows=)
CREATE TABLE demo.p AS SELECT * FROM product;
ANALYZE demo.p;
SELECT pg_relation_size('demo.p') / 8192 AS pages;
EXPLAIN (ANALYZE, BUFFERS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM demo.p WHERE sugars > 40;
EXPLAIN (ANALYZE, BUFFERS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM demo.p WHERE food_group = 'Sugary snacks';
EXPLAIN (ANALYZE, BUFFERS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM demo.p WHERE food_group = 'Sugary snacks' AND food_subgroup = 'Biscuits and cakes';
-- tell the planner that the two columns go together, and ask again
CREATE STATISTICS demo.p_group_sub (mcv) ON food_group, food_subgroup FROM demo.p;
ANALYZE demo.p;
EXPLAIN (ANALYZE, BUFFERS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM demo.p WHERE food_group = 'Sugary snacks' AND food_subgroup = 'Biscuits and cakes';
