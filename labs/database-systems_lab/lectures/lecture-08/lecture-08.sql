-- Lecture 8: Subqueries
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-08.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Query
-- products that list an additive of class 'colour'           (semi-join with IN)
SELECT code, product_name FROM product
WHERE code IN (SELECT pa.code FROM product_additive pa JOIN additive a USING (tag)
               WHERE a.additive_class = 'colour');
-- the same with EXISTS, correlated: the subquery mentions p.code from outside
SELECT p.code, p.product_name FROM product p
WHERE EXISTS (SELECT 1 FROM product_additive pa JOIN additive a USING (tag)
              WHERE pa.code = p.code AND a.additive_class = 'colour');

-- 2. NOT IN and NOT EXISTS when the subquery holds a NULL
-- products whose brand key is not the brand key of any product of NOVA group 1
SELECT count(*) AS not_in FROM product
WHERE brand_key NOT IN (SELECT brand_key FROM product WHERE nova_group = 1);
SELECT count(*) AS not_exists FROM product p
WHERE NOT EXISTS (SELECT 1 FROM product q
                  WHERE q.nova_group = 1 AND q.brand_key = p.brand_key);
SELECT count(*) AS nova1_without_brand FROM product WHERE nova_group = 1 AND brand_key IS NULL;

-- 3. Query
WITH sizes AS (SELECT brand_key, count(*) AS n FROM product GROUP BY brand_key)
SELECT brand_key, n FROM sizes WHERE n = (SELECT max(n) FROM sizes);

-- 4. Query
SELECT p.code FROM product p
WHERE NOT EXISTS (SELECT 1 FROM (VALUES ('vegan'), ('no-gluten')) AS req(label)
                  WHERE NOT EXISTS (SELECT 1 FROM product_label l
                                    WHERE l.code = p.code AND l.label = req.label));
