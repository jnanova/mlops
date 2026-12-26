-- server.sql (Lab 5): code that runs inside the server: a trigger that keeps an audit of changes, and a function.
-- It works on l05.product_copy, a copy of a few columns of food.product, so that food is never changed.
CREATE SCHEMA IF NOT EXISTS l05;
DROP TABLE IF EXISTS l05.product_copy, l05.audit CASCADE;
CREATE TABLE l05.product_copy AS
SELECT code, product_name, nova_group, energy_kcal, fat, carbohydrates, protein, last_modified
FROM food.product;
ALTER TABLE l05.product_copy ADD PRIMARY KEY (code);
CREATE TABLE l05.audit (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code       text NOT NULL,
    old_nova   smallint,
    new_nova   smallint,
    changed_at timestamptz NOT NULL DEFAULT now(),
    changed_by text NOT NULL DEFAULT current_user
);

-- A row-level trigger: BEFORE each UPDATE of a row of l05.product_copy, set its last_modified to now(); AFTER the
-- update, if the NOVA group changed (IS DISTINCT FROM: NULL to 4 is a change), add a row to l05.audit.
-- TODO 5.6: A trigger function in PL/pgSQL, and two triggers

-- A function in SQL: the energy that the label's fat, carbohydrates and protein imply (9, 4 and 4 kcal per gram),
-- as a share of the energy on the label, rounded to 3 places. NULL if the label's energy is 0.
-- TODO 5.7: A function written in SQL
