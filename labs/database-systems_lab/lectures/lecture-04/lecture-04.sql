-- Lecture 4: Relational algebra: joins and beyond
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-04.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. A join, an outer join and a division in SQL
-- natural join: products with their labels (only products that have one)
SELECT count(*) AS joined FROM product JOIN product_label USING (code);
-- left outer join: every product, with its labels if any; the unmatched ones have NULL
SELECT count(*) AS rows, count(*) FILTER (WHERE l.label IS NULL) AS no_label
FROM product p LEFT JOIN product_label l ON l.code = p.code;
-- division: the products that carry both labels vegan and no-gluten
SELECT code FROM product_label
WHERE label IN ('vegan', 'no-gluten')
GROUP BY code HAVING count(*) = 2
ORDER BY code LIMIT 5;
