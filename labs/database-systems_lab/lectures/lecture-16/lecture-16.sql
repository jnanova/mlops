-- Lecture 16: Functional dependencies
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-16.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Testing dependencies in the data
-- an FD X -> Y fails in the data if some value of X comes with two different values of Y
SELECT 'tag -> name' AS fd,
       count(*) AS values_of_x_that_break_it
FROM (SELECT tag FROM release.additives GROUP BY tag HAVING count(DISTINCT name) > 1) AS x
UNION ALL
SELECT 'food_subgroup -> food_group',
       count(*) FROM (SELECT food_subgroup FROM release.products WHERE food_subgroup IS NOT NULL
                      GROUP BY food_subgroup HAVING count(DISTINCT food_group) > 1) AS x
UNION ALL
SELECT 'brand -> brand_key',
       count(*) FROM (SELECT brand FROM release.products WHERE brand IS NOT NULL
                      GROUP BY brand HAVING count(DISTINCT brand_key) > 1) AS x
UNION ALL
SELECT 'brand_key -> brand',
       count(*) FROM (SELECT brand_key FROM release.products WHERE brand_key IS NOT NULL
                      GROUP BY brand_key HAVING count(DISTINCT brand) > 1) AS x
UNION ALL
SELECT 'product_name -> code',
       count(*) FROM (SELECT product_name FROM release.products WHERE product_name IS NOT NULL
                      GROUP BY product_name HAVING count(DISTINCT code) > 1) AS x
ORDER BY values_of_x_that_break_it, fd;
