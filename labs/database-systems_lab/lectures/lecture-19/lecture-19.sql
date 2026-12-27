-- Lecture 19: Storage: pages, records and files
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-19.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Rows, pages and slots of the table product
-- a row's ctid is (page, slot)
SELECT ctid, code, product_name FROM product ORDER BY code LIMIT 3;
SELECT pg_relation_size('product') / 8192 AS pages, count(*) AS rows,
       round(count(*) / (pg_relation_size('product') / 8192.0), 1) AS rows_per_page
FROM product;
-- the header of page 0, and its first three line pointers (pageinspect)
SELECT lower, upper, (lower - 24) / 4 AS slots, upper - lower AS free_bytes
FROM page_header(get_raw_page('food.product', 0));
SELECT lp, lp_off, lp_flags, lp_len FROM heap_page_items(get_raw_page('food.product', 0)) LIMIT 3;
