-- Lecture 1: Why database systems
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-01.sql

-- 1. One question, asked in SQL
SELECT food_group,
       count(*)                                 AS products,
       sum(CASE WHEN nova_group = 4 THEN 1 END) AS nova4
FROM product
WHERE food_group IS NOT NULL
GROUP BY food_group
ORDER BY nova4 DESC NULLS LAST
LIMIT 5;
