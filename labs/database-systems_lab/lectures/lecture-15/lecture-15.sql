-- Lecture 15: From ER diagrams to tables; anomalies
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-15.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. The three anomalies in a wide table
CREATE TABLE demo.w AS
SELECT a.code, p.product_name, a.tag, a.name
FROM release.additives a JOIN release.products p USING (code);
ALTER TABLE demo.w ADD PRIMARY KEY (code, tag);
SELECT count(*) AS rows, count(DISTINCT tag) AS additives,
       count(*) FILTER (WHERE tag = 'en:e330') AS rows_naming_e330 FROM demo.w;
-- update anomaly: a rename that reaches only some of the copies
UPDATE demo.w SET name = 'Citric acid (E330)' WHERE tag = 'en:e330' AND code < '8900000000000';
SELECT name, count(*) FROM demo.w WHERE tag = 'en:e330' GROUP BY name ORDER BY name;
-- insertion anomaly: an additive that no product lists yet has no code to go with it
INSERT INTO demo.w (code, tag, name) VALUES (NULL, 'en:e1520', 'Propylene glycol');
-- deletion anomaly: E1000 is listed by one product; deleting that product's rows forgets the additive
DELETE FROM demo.w WHERE code = '8901262152631';
SELECT count(*) AS rows_about_e1000 FROM demo.w WHERE tag = 'en:e1000';
