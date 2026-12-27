-- Lecture 17: Normal forms and decomposition
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-17.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. A lossy and a lossless decomposition, joined back
CREATE TABLE demo.r AS SELECT code, food_group, nova_group FROM product WHERE food_group IS NOT NULL;
-- lossy: the common attribute food_group is a key of neither part
CREATE TABLE demo.r1 AS SELECT DISTINCT code, food_group FROM demo.r;
CREATE TABLE demo.r2 AS SELECT DISTINCT food_group, nova_group FROM demo.r;
-- lossless: the common attribute code is a key of both parts
CREATE TABLE demo.r3 AS SELECT DISTINCT code, nova_group FROM demo.r;
SELECT (SELECT count(*) FROM demo.r)                          AS original,
       (SELECT count(*) FROM demo.r1 NATURAL JOIN demo.r2)    AS lossy_join,
       (SELECT count(*) FROM demo.r1 NATURAL JOIN demo.r3)    AS lossless_join;
