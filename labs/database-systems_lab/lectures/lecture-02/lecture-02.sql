-- Lecture 2: The relational model
-- To run it, type in a terminal in this folder:  python3 ../common/db.py psql -f lecture-02.sql

-- 1. Is code a key of the release? Are the other attributes?
SELECT count(*)                      AS products,
       count(DISTINCT code)          AS codes,
       count(product_name)           AS names_given,
       count(DISTINCT product_name)  AS distinct_names,
       count(nova_group)             AS nova_given
FROM release.products;
