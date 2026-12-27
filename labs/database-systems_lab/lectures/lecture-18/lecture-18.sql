-- Lecture 18: Design algorithms and design in practice
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-18.sql

-- 1. Two independent lists in one table: an MVD
-- the products that have both a list of labels and a list of ingredients
WITH both_lists AS (
  SELECT code, l.n AS labels, i.n AS ingredients
  FROM (SELECT code, count(*) AS n FROM product_label GROUP BY code) AS l
  JOIN (SELECT code, count(*) AS n FROM ingredient GROUP BY code) AS i USING (code))
SELECT count(*) AS products, sum(labels + ingredients) AS rows_in_two_tables,
       sum(labels * ingredients) AS rows_in_one_table, max(labels * ingredients) AS most_for_one_product
FROM both_lists;
