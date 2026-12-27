-- Lecture 18: Design algorithms and design in practice
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-18.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Two independent lists in one table: an MVD
-- the products that have both a list of labels and a list of ingredients
WITH both_lists AS (
  SELECT code, l.n AS labels, i.n AS ingredients
  FROM (SELECT code, count(*) AS n FROM product_label GROUP BY code) AS l
  JOIN (SELECT code, count(*) AS n FROM ingredient GROUP BY code) AS i USING (code))
SELECT count(*) AS products, sum(labels + ingredients) AS rows_in_two_tables,
       sum(labels * ingredients) AS rows_in_one_table, max(labels * ingredients) AS most_for_one_product
FROM both_lists;
