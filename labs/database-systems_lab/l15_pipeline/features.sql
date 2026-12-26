-- features.sql (Lab 15): what the model sees, defined once, in the database.
DROP SCHEMA IF EXISTS l15 CASCADE;
CREATE SCHEMA l15;

-- l15.features: one row per product with a NOVA group: code, created, energy_kcal, fat, carbohydrates, sugars,
-- protein, salt (as in food.product; sugars and salt may be NULL), additives (the number of its additives in
-- food.product_additive, 0 if none), ingredients (the number of its rows in food.ingredient, 0 if none), and the
-- target y = 1 if nova_group is 4, else 0. Count with scalar subqueries.
-- TODO 15.1: Features as a view

-- l15.hash_split: code and part ('test' or 'train'). The same product is often entered twice under two barcodes,
-- so the split hashes a group key, not the code: key = coalesce(brand_key, '') || '|' || lower(coalesce(
-- product_name, code)); the part is 'test' when the first byte of md5(key) is below 51 (about 20%), else 'train'.
-- get_byte(decode(md5(key), 'hex'), 0) is that byte.
-- TODO 15.2: A split by hash: stable, and duplicates on one side

-- l15.time_split: code, part: the products created after the cutoff are 'test', the others 'train'. The cutoff
-- is the time below which 80% of the products of l15.features were created: percentile_disc(0.8) WITHIN GROUP
-- (ORDER BY created), in a CTE.
-- TODO 15.3: A split by time: train on the past, test on the future

CREATE TABLE l15.snapshot_log (
    name       text PRIMARY KEY,
    rows       bigint NOT NULL,
    content    text NOT NULL,             -- md5 of the snapshot's rows, in order of code
    taken_at   timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE l15.prediction (
    code          text NOT NULL,
    model_version text NOT NULL,
    p             float8 NOT NULL CHECK (p BETWEEN 0 AND 1),
    scored_at     timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (code, model_version)
);
