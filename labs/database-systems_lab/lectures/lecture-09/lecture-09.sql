-- Lecture 9: Changing data; SQL and the algebra
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-09.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Query
INSERT INTO brand (brand_key, brand_name) VALUES ('newbrand', 'New Brand');
INSERT INTO food_group (group_name) SELECT DISTINCT food_group FROM release.products WHERE food_group IS NOT NULL;
UPDATE product SET sugars = 0 WHERE code = '00348835' AND sugars IS NULL;
DELETE FROM product_label WHERE label = 'green-dot';

-- 2. INSERT, UPDATE, DELETE and an upsert
CREATE TABLE demo.score (code text PRIMARY KEY, model text NOT NULL, p_nova4 float8 NOT NULL);
INSERT INTO demo.score VALUES ('00348835', 'v1', 0.91), ('0001241000224', 'v1', 0.40);
INSERT INTO demo.score VALUES ('00348835', 'v2', 0.88);             -- the key is taken
INSERT INTO demo.score VALUES ('00348835', 'v2', 0.88), ('0041056003003', 'v2', 0.97)
ON CONFLICT (code) DO UPDATE SET model = EXCLUDED.model, p_nova4 = EXCLUDED.p_nova4;
UPDATE demo.score SET p_nova4 = round(p_nova4::numeric, 1) WHERE model = 'v2' RETURNING code, p_nova4;
DELETE FROM demo.score WHERE p_nova4 < 0.5;
SELECT * FROM demo.score ORDER BY code;
