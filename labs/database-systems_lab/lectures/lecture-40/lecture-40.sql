-- Lecture 40: Column stores and analytics
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-40.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Query
SELECT st.kind, c.is_weekend, count(*) AS sales, GROUPING(st.kind, c.is_weekend) AS level
FROM shop.sale s JOIN shop.store st USING (store_id) JOIN shop.calendar c USING (day)
GROUP BY CUBE (st.kind, c.is_weekend)
ORDER BY level, st.kind, c.is_weekend;
