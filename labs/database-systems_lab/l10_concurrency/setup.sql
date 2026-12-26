-- setup.sql (Lab 10, given): the stock of five products in two stores, ten units each.
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE SCHEMA IF NOT EXISTS l10;
DROP TABLE IF EXISTS l10.stock;
CREATE TABLE l10.stock (
    store_id int,
    code     text,
    units    int NOT NULL CHECK (units >= 0),
    PRIMARY KEY (store_id, code)
);
INSERT INTO l10.stock
SELECT s, code, 10
FROM (SELECT code FROM food.product ORDER BY code LIMIT 5) p, generate_series(1, 2) s
ORDER BY s, code;
