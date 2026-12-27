-- Lecture 23: Other indexes, and using indexes well
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-23.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Four indexes on one million made-up sales
CREATE TABLE demo.s AS SELECT * FROM shop.sale;
VACUUM ANALYZE demo.s;
CREATE INDEX s_id_btree ON demo.s (sale_id);
CREATE INDEX s_id_hash ON demo.s USING hash (sale_id);
CREATE INDEX s_day_btree ON demo.s (day);
CREATE INDEX s_day_brin ON demo.s USING brin (day);
SELECT c.relname AS index, am.amname AS method, pg_relation_size(c.oid) / 8192 AS pages
FROM pg_index i JOIN pg_class c ON c.oid = i.indexrelid JOIN pg_am am ON am.oid = c.relam
WHERE i.indrelid = 'demo.s'::regclass ORDER BY pages DESC;
-- one week of sales through the BRIN index alone
DROP INDEX demo.s_day_btree;
EXPLAIN (ANALYZE, BUFFERS OFF, COSTS OFF, TIMING OFF)
SELECT count(*) FROM demo.s WHERE day BETWEEN '2025-03-15' AND '2025-03-21';
