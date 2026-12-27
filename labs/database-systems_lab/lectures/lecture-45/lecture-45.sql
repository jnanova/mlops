-- Lecture 45: Choosing a database; retrieval for language models; the course in review
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-45.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Nearest by embedding, filtered by facts: one query
-- like MAGGI MASALA NOODLES (nearest by embedding), labelled vegetarian, and not ultra-processed
SELECT p.product_name, b.brand_name, p.nova_group, round((i.emb <=> q.emb)::numeric, 3) AS distance
FROM demo.item AS q
JOIN demo.item AS i ON i.code <> q.code
JOIN food.product AS p ON p.code = i.code
LEFT JOIN food.brand AS b ON b.brand_key = p.brand_key
WHERE q.code = '8901058004144'
  AND p.nova_group < 4
  AND EXISTS (SELECT 1 FROM food.product_label AS l WHERE l.code = i.code AND l.label = 'vegetarian')
ORDER BY i.emb <=> q.emb
LIMIT 5;
