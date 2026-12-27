-- Lecture 44: Snapshots, versions and drift
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-44.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. A content hash: what it notices, and why it needs an order
CREATE TABLE demo.snap AS
SELECT code, food_group, nova_group, sugars FROM food.product WHERE nova_group IS NOT NULL;
-- the content hash: every row as text, in order of code, joined, hashed
SELECT count(*) AS rows, md5(string_agg(t::text, E'\n' ORDER BY t.code)) AS content FROM demo.snap t;
-- the same without ORDER BY: the rows in the order in which a scan finds them
SELECT md5(string_agg(t::text, E'\n')) AS unordered FROM demo.snap t;
-- one value changes: the content hash changes
UPDATE demo.snap SET sugars = sugars + 0.01 WHERE code = '8901058004144';
SELECT md5(string_agg(t::text, E'\n' ORDER BY t.code)) AS content FROM demo.snap t;
-- the value is put back: the content hash is the old one again
UPDATE demo.snap SET sugars = sugars - 0.01 WHERE code = '8901058004144';
SELECT md5(string_agg(t::text, E'\n' ORDER BY t.code)) AS content FROM demo.snap t;
-- but not the unordered one: the updates moved the row to the end of the table
SELECT md5(string_agg(t::text, E'\n')) AS unordered,
       (SELECT ctid FROM demo.snap WHERE code = '8901058004144') AS row_now_at
FROM demo.snap t;

-- 2. Query
CREATE TABLE price_history (
    code        text NOT NULL,
    price_paise int NOT NULL,
    valid_from  timestamptz NOT NULL,
    valid_to    timestamptz,                     -- NULL: still valid
    PRIMARY KEY (code, valid_from)
);
-- a new price, in one transaction: close the current row, open a new one
UPDATE price_history SET valid_to = now() WHERE code = $1 AND valid_to IS NULL;
INSERT INTO price_history (code, price_paise, valid_from) VALUES ($1, $2, now());
-- the price at time t
SELECT price_paise FROM price_history
WHERE code = $1 AND valid_from <= $3 AND ($3 < valid_to OR valid_to IS NULL);
