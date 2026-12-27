-- Lecture 11: Views and recursive queries
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-11.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. The ancestors of a category; a view; a materialised view
-- the ancestors of one category, each with the length of the shortest chain of parents that reaches it
WITH RECURSIVE up(tag, depth) AS (
    SELECT 'en:chocolate-sandwich-cookies'::text, 0
  UNION
    SELECT cp.parent, up.depth + 1
    FROM up JOIN category_parent AS cp ON cp.tag = up.tag
)
SELECT tag, min(depth) AS depth FROM up GROUP BY tag ORDER BY depth, tag;
-- a view stores no rows and shows the data as it is now; a materialised view stores the rows of its last refresh
CREATE TABLE demo.stock (item text PRIMARY KEY, qty int NOT NULL);
INSERT INTO demo.stock VALUES ('rice', 40), ('dal', 25);
CREATE VIEW demo.stock_v AS SELECT sum(qty) AS total FROM demo.stock;
CREATE MATERIALIZED VIEW demo.stock_m AS SELECT sum(qty) AS total FROM demo.stock;
INSERT INTO demo.stock VALUES ('atta', 10);
SELECT (SELECT total FROM demo.stock_v) AS view_now, (SELECT total FROM demo.stock_m) AS materialised;
REFRESH MATERIALIZED VIEW demo.stock_m;
SELECT total AS materialised_after_refresh FROM demo.stock_m;
