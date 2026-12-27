-- Lecture 6: SQL queries
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-06.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Bags, sets and joins
SELECT count(*) AS rows, count(DISTINCT brand_key) AS brands FROM product;
-- UNION removes duplicates; UNION ALL keeps them
SELECT count(*) AS union_rows FROM (
  SELECT code FROM product_label WHERE label = 'vegetarian'
  UNION SELECT code FROM product_label WHERE label = 'vegan') u;
SELECT count(*) AS union_all_rows FROM (
  SELECT code FROM product_label WHERE label = 'vegetarian'
  UNION ALL SELECT code FROM product_label WHERE label = 'vegan') u;
-- the condition in ON keeps every product; the condition in WHERE does not
SELECT count(*) AS on_rows FROM product p
  LEFT JOIN product_label l ON l.code = p.code AND l.label = 'vegan';
SELECT count(*) AS where_rows FROM product p
  LEFT JOIN product_label l ON l.code = p.code WHERE l.label = 'vegan';
