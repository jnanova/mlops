-- Lecture 1: Why database systems
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-01.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. One question, asked in SQL
SELECT food_group,
       count(*)                                 AS products,
       sum(CASE WHEN nova_group = 4 THEN 1 END) AS nova4
FROM product
WHERE food_group IS NOT NULL
GROUP BY food_group
ORDER BY nova4 DESC NULLS LAST
LIMIT 5;
