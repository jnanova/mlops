-- Lecture 5: SQL: defining data
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-05.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Constraints at work
CREATE TABLE demo.grp (name text PRIMARY KEY);
CREATE TABLE demo.item (
    code  text PRIMARY KEY,
    grp   text REFERENCES demo.grp ON DELETE CASCADE,
    nova  smallint CHECK (nova BETWEEN 1 AND 4),
    sugar float8, carbs float8,
    CONSTRAINT rule_parts CHECK (sugar <= carbs + 0.5)
);
INSERT INTO demo.grp VALUES ('snacks');
INSERT INTO demo.item VALUES ('1', 'snacks', 4, 20, 60);
INSERT INTO demo.item VALUES ('1', 'snacks', 3, 10, 50);     -- the same key
INSERT INTO demo.item VALUES ('2', 'drinks', 1, 5, 5);       -- no such group
INSERT INTO demo.item VALUES ('3', 'snacks', 5, 5, 5);       -- NOVA 5
INSERT INTO demo.item VALUES ('4', 'snacks', 2, 30, 10);     -- sugar above carbs
INSERT INTO demo.item VALUES ('5', 'snacks', 2, NULL, 10);   -- no sugar: UNKNOWN passes
DELETE FROM demo.grp WHERE name = 'snacks';
SELECT count(*) AS items_left FROM demo.item;
