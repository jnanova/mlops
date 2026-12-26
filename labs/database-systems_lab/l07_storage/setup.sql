-- setup.sql (Lab 7, given): a small table to look at page by page, and the extension that reads raw pages.
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE SCHEMA IF NOT EXISTS l07;
DROP TABLE IF EXISTS l07.p;
CREATE TABLE l07.p AS
SELECT code, product_name, energy_kcal FROM food.product ORDER BY code;
