-- Lecture 20: The buffer manager
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-20.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. A large scan and its ring
-- a fresh copy of the made-up sales, about 8,400 pages; the copy itself is written through a ring of 16 MB
CREATE TABLE demo.s AS SELECT * FROM shop.sale;
SET max_parallel_workers_per_gather = 0;      -- one process, so that the counts are simple
SELECT count(*) AS frames_of_s FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('demo.s');
-- two scans of the whole table: pages found in the pool (hit) and pages read from the operating system (read)
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF) SELECT count(*) FROM demo.s;
CHECKPOINT;                                   -- writes to disk the pages that the first scan changed
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF) SELECT count(*) FROM demo.s;
SELECT count(*) AS frames_of_s, round(avg(usagecount), 1) AS avg_usage
FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('demo.s');
DROP TABLE demo.s;
