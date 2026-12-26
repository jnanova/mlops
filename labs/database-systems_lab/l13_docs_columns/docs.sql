-- docs.sql (Lab 13): one JSONB document per product, holding what the normalised schema keeps in six tables.
DROP SCHEMA IF EXISTS l13 CASCADE;
CREATE SCHEMA l13;

-- l13.doc(code text PRIMARY KEY, doc jsonb NOT NULL). Each document is an object with the keys
--   code, name (product_name), brand (brand_name from food.brand, or null), group (food_group), nova (nova_group),
--   nutrients: an object with energy_kcal, fat, sugars, protein and salt,
--   additives: an array of objects {tag, e_number, class} (additive_class) in order of tag ([] if none),
--   labels: an array of the label strings in alphabetical order ([] if none),
--   ingredients: an array of the ingredient strings in order of rank ([] if none).
-- Build each array with a scalar subquery: coalesce((SELECT jsonb_agg(... ORDER BY ...) FROM ...), '[]').
-- TODO 13.1: From tables to documents

-- A GIN index on the documents, l13.doc_gin, with the operator class jsonb_path_ops: it indexes every path to a
-- value, and serves the containment operator @>. Then ANALYZE l13.doc.
-- TODO 13.2: A GIN index for containment
