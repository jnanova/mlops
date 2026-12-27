-- Lecture 38: Document stores and JSONB
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-38.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Products as documents
CREATE TABLE demo.doc AS
SELECT p.code,
       jsonb_build_object(
           'name', p.product_name, 'group', p.food_group, 'nova', p.nova_group,
           'labels', coalesce((SELECT jsonb_agg(l.label ORDER BY l.label) FROM food.product_label l
                               WHERE l.code = p.code), '[]'),
           'additives', coalesce((SELECT jsonb_agg(jsonb_build_object('e', a.e_number, 'class', a.additive_class)
                                                   ORDER BY a.tag)
                                  FROM food.product_additive pa JOIN food.additive a USING (tag)
                                  WHERE pa.code = p.code), '[]')) AS doc
FROM food.product p;
ALTER TABLE demo.doc ADD PRIMARY KEY (code);
-- one document
SELECT jsonb_pretty(doc) FROM demo.doc WHERE code = '8901058004144';
-- json keeps the text as written; jsonb parses it: keys sorted, the last duplicate kept, spaces gone
SELECT '{"b": 1, "a": 2, "a": 3}'::json AS as_json, '{"b": 1, "a": 2, "a": 3}'::jsonb AS as_jsonb;
-- containment: vegetarian products with an emulsifier, in one group
SELECT doc->>'name' AS name, doc->'labels' AS labels, jsonb_array_length(doc->'additives') AS additives
FROM demo.doc
WHERE doc @> '{"labels": ["vegetarian"], "additives": [{"class": "emulsifier"}]}'
  AND doc->>'group' = 'Cereals and potatoes'
ORDER BY code LIMIT 3;
CREATE INDEX doc_gin ON demo.doc USING gin (doc jsonb_path_ops);
ANALYZE demo.doc;
EXPLAIN (COSTS OFF)
SELECT count(*) FROM demo.doc WHERE doc @> '{"labels": ["vegetarian"], "additives": [{"class": "emulsifier"}]}';
SELECT count(*) FROM demo.doc WHERE doc @> '{"labels": ["vegetarian"], "additives": [{"class": "emulsifier"}]}';
SELECT pg_size_pretty(pg_relation_size('demo.doc')) AS documents,
       pg_size_pretty(pg_relation_size('demo.doc_gin')) AS gin_index;
