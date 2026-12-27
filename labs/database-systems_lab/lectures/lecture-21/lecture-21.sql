-- Lecture 21: Indexes and the B+ tree
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-21.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. PostgreSQL’s B-tree on the codes of the products
-- the primary key's index: its levels, its pages and how full its leaves are
SELECT tree_level + 1 AS levels, index_size / 8192 AS pages, leaf_pages, round(avg_leaf_density) AS leaf_fill_pct
FROM pgstatindex('food.product_pkey');
-- a lookup by code goes down the tree and then to the row's page
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF) SELECT product_name FROM product WHERE code = '8901262152631';
-- a range of codes walks along the leaves
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF) SELECT count(*) FROM product WHERE code BETWEEN '8901' AND '8902';
