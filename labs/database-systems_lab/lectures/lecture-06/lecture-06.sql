-- Lecture 6: SQL queries
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-06.sql

-- 1. Query
SELECT [DISTINCT] e1, e2, ...      -- 3. projection (computed expressions allowed)
FROM t1, t2, ...                   -- 1. product of the tables
WHERE condition                    -- 2. selection
ORDER BY ...  LIMIT n;             -- 4. order and cut the result

-- 2. Query
-- 1. the product and a condition in WHERE (the oldest form)
SELECT p.product_name, l.label FROM product p, product_label l WHERE l.code = p.code;
-- 2. JOIN ... ON: the join condition next to the join
SELECT p.product_name, l.label FROM product p JOIN product_label l ON l.code = p.code;
-- 3. USING: equality on columns with the same name, kept once
SELECT product_name, label FROM product JOIN product_label USING (code);

-- 3. Bags, sets and joins
SELECT count(*) AS rows, count(DISTINCT brand_key) AS brands FROM product;
-- UNION removes duplicates; UNION ALL keeps them
SELECT count(*) AS union_rows FROM (
  SELECT code FROM product_label WHERE label = 'vegetarian'
  UNION SELECT code FROM product_label WHERE label = 'vegan') u;
SELECT count(*) AS union_all_rows FROM (
  SELECT code FROM product_label WHERE label = 'vegetarian'
  UNION ALL SELECT code FROM product_label WHERE label = 'vegan') u;
-- the condition in ON keeps every product; the condition in WHERE does not
SELECT count(*) AS on_rows FROM product p
  LEFT JOIN product_label l ON l.code = p.code AND l.label = 'vegan';
SELECT count(*) AS where_rows FROM product p
  LEFT JOIN product_label l ON l.code = p.code WHERE l.label = 'vegan';
