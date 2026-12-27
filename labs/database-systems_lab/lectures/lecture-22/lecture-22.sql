-- Lecture 22: B+ trees: insertion, deletion and bulk loading
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-22.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. How full is a B-tree: random inserts, sorted inserts, a rebuild; and duplicates
-- 200,000 keys inserted into an index in a scrambled order, and the same keys in increasing order
CREATE TABLE demo.r (k int); CREATE INDEX r_k ON demo.r (k);
CREATE TABLE demo.a (k int); CREATE INDEX a_k ON demo.a (k);
INSERT INTO demo.r SELECT g FROM generate_series(1, 200000) g ORDER BY md5(g::text);
INSERT INTO demo.a SELECT g FROM generate_series(1, 200000) g ORDER BY g;
SELECT 'scrambled order' AS inserted, tree_level + 1 AS levels, leaf_pages, round(avg_leaf_density) AS leaf_fill_pct
FROM pgstatindex('demo.r_k')
UNION ALL
SELECT 'increasing order', tree_level + 1, leaf_pages, round(avg_leaf_density) FROM pgstatindex('demo.a_k');
-- the scrambled index rebuilt by bulk loading
REINDEX INDEX demo.r_k;
SELECT 'rebuilt' AS inserted, tree_level + 1 AS levels, leaf_pages, round(avg_leaf_density) AS leaf_fill_pct
FROM pgstatindex('demo.r_k');
-- one million made-up sales, 40 stores: an index on the store with and without deduplication
CREATE TABLE demo.d AS SELECT store_id FROM shop.sale;
CREATE INDEX d_dedup ON demo.d (store_id);
CREATE INDEX d_plain ON demo.d (store_id) WITH (deduplicate_items = off);
SELECT 'deduplicated' AS store_index, pg_relation_size('demo.d_dedup') / 8192 AS pages
UNION ALL SELECT 'one entry per row', pg_relation_size('demo.d_plain') / 8192;
