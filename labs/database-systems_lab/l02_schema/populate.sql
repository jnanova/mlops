-- populate.sql (Lab 2): fills the schema food from the release with INSERT ... SELECT, one table at a time, in an
-- order that the foreign keys allow (a row can refer only to rows that are already there).
SET search_path TO food;

-- Given: the groups and subgroups that the products use.
INSERT INTO food_group (group_name)
SELECT DISTINCT food_group FROM release.products WHERE food_group IS NOT NULL;
INSERT INTO food_subgroup (subgroup_name, group_name)
SELECT DISTINCT food_subgroup, food_group FROM release.products WHERE food_subgroup IS NOT NULL;

-- TODO 2.6: Brands: one row per key, with the spelling written most often

-- TODO 2.7: Products: the columns of the release that belong to a product

-- TODO 2.8: Additives, their products, ingredients and labels

-- Given: the taxonomy, and each product's categories that the taxonomy knows (the others are free text).
INSERT INTO category (tag, name) SELECT tag, name FROM release.categories;
INSERT INTO category_parent (tag, parent) SELECT tag, parent FROM release.category_parents;
INSERT INTO product_category (code, tag)
SELECT DISTINCT p.code, t.tag
FROM release.products AS p
CROSS JOIN LATERAL unnest(string_to_array(p.categories_tags, ',')) AS t(tag)
WHERE t.tag IN (SELECT tag FROM category);

ANALYZE;
