-- Lecture 5: SQL: defining data
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-05.sql

-- 1. Query
CREATE TABLE brand (
    brand_key  text PRIMARY KEY CHECK (brand_key ~ '^[a-z0-9]+$'),
    brand_name text NOT NULL
);

CREATE TABLE product (
    code             text PRIMARY KEY CHECK (code ~ '^[0-9]+$'),
    product_name     text,
    brand_key        text REFERENCES brand,
    food_group       text REFERENCES food_group,
    food_subgroup    text,
    nova_group       smallint CHECK (nova_group BETWEEN 1 AND 4),
    nutriscore_grade char(1) CHECK (nutriscore_grade IN ('a', 'b', 'c', 'd', 'e')),
    energy_kcal      float8 NOT NULL,
    fat              float8 NOT NULL,
    sugars           float8,
    carbohydrates    float8 NOT NULL,
    created          timestamptz NOT NULL,
    last_modified    timestamptz NOT NULL,
    CHECK (last_modified >= created),
    CONSTRAINT rule_parts CHECK (sugars <= carbohydrates + 0.5),
    FOREIGN KEY (food_group, food_subgroup) REFERENCES food_subgroup (group_name, subgroup_name)
    -- ... and the other columns of the release
);

-- 2. Constraints at work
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
