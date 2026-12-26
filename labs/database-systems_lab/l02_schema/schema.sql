-- schema.sql (Lab 2): the schema food, the course's design of the release as a relational database.
--
-- The release holds one wide table of products, with the additives, labels and categories of each product packed
-- into one text column each, and three long tables. This file makes eleven tables in which every fact is stored
-- once, with keys, foreign keys and CHECK constraints, so that the database itself refuses data that break them.
-- Run it with make test (which then checks it), or make sql F=schema.sql. It starts again from nothing every time.
DROP SCHEMA IF EXISTS food CASCADE;
CREATE SCHEMA food;
SET search_path TO food;

-- Given: the food groups of the Open Food Facts taxonomy, and their subgroups. A subgroup belongs to one group.
CREATE TABLE food_group (
    group_name    text PRIMARY KEY
);
CREATE TABLE food_subgroup (
    subgroup_name text PRIMARY KEY,
    group_name    text NOT NULL REFERENCES food_group,
    UNIQUE (group_name, subgroup_name)      -- what the composite foreign key of product refers to
);

-- TODO 2.1: Brands: the key, and the name most often written

-- TODO 2.2: Products: the key, the types, and the rules of a single row

-- TODO 2.3: The four rules of quality of the release, as named constraints

-- TODO 2.4: Additives: an entity of its own, and a many-to-many relationship with products

-- TODO 2.5: The lists of each product: ingredients in order, and labels

-- Given: the taxonomy of categories (a category may have several parents) and the categories of each product.
CREATE TABLE category (
    tag  text PRIMARY KEY,
    name text
);
CREATE TABLE category_parent (
    tag    text REFERENCES category,
    parent text REFERENCES category,
    PRIMARY KEY (tag, parent),
    CHECK (tag <> parent)
);
CREATE TABLE product_category (
    code text REFERENCES product ON DELETE CASCADE,
    tag  text REFERENCES category,
    PRIMARY KEY (code, tag)
);
