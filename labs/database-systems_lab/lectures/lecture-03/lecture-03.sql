-- Lecture 3: Relational algebra: the basic operators
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-03.sql

-- 1. The basic operators in SQL
-- selection and projection: the names of the products of NOVA group 4 with more than 60 g of sugars
SELECT DISTINCT product_name
FROM product
WHERE nova_group = 4 AND sugars > 60
ORDER BY product_name
LIMIT 5;
-- difference: codes labelled vegetarian but not vegan, counted
SELECT count(*) AS vegetarian_not_vegan
FROM (SELECT code FROM product_label WHERE label = 'vegetarian'
      EXCEPT
      SELECT code FROM product_label WHERE label = 'vegan') AS d;
