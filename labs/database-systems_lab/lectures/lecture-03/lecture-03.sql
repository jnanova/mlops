-- Lecture 3: Relational algebra: the basic operators
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-03.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. The basic operators in SQL
-- selection and projection: the names of the products of NOVA group 4 with more than 60 g of sugars
SELECT DISTINCT product_name
FROM product
WHERE nova_group = 4 AND sugars > 60
ORDER BY product_name
LIMIT 5;
-- difference: codes labelled vegetarian but not vegan, counted
SELECT count(*) AS vegetarian_not_vegan
FROM (SELECT code FROM product_label WHERE label = 'vegetarian'
      EXCEPT
      SELECT code FROM product_label WHERE label = 'vegan') AS d;
