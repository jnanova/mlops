-- Lecture 28: Transactions
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-28.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. All or nothing, and a savepoint
CREATE TABLE demo.acct (id int PRIMARY KEY, balance int NOT NULL CHECK (balance >= 0));
INSERT INTO demo.acct VALUES (1, 100), (2, 50);
-- a transfer of 120 from account 1 to account 2: the second update breaks the CHECK
BEGIN;
UPDATE demo.acct SET balance = balance + 120 WHERE id = 2;
UPDATE demo.acct SET balance = balance - 120 WHERE id = 1;
SELECT * FROM demo.acct ORDER BY id;
ROLLBACK;
SELECT * FROM demo.acct ORDER BY id;
-- a transfer of 30, and a fee of 80 that would overdraw the account: undo only the fee
BEGIN;
UPDATE demo.acct SET balance = balance - 30 WHERE id = 1;
SAVEPOINT before_fee;
UPDATE demo.acct SET balance = balance - 80 WHERE id = 1;
ROLLBACK TO SAVEPOINT before_fee;
UPDATE demo.acct SET balance = balance + 30 WHERE id = 2;
COMMIT;
SELECT * FROM demo.acct ORDER BY id;
