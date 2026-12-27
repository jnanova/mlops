-- Lecture 2: The relational model
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-02.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Is code a key of the release? Are the other attributes?
SELECT count(*)                      AS products,
       count(DISTINCT code)          AS codes,
       count(product_name)           AS names_given,
       count(DISTINCT product_name)  AS distinct_names,
       count(nova_group)             AS nova_given
FROM release.products;
