-- q07_sweet.sql (Lab 3): the products whose sugars are more than twice the average sugars of their own food
-- subgroup. Write it with a correlated subquery: a subquery that refers to the row of the outer query, so that the
-- average is computed for the subgroup of each product. Columns code, food_subgroup, sugars, sorted by code.
-- Products without a subgroup or without sugars are left out (the comparison is not true for them).
-- TODO 3.7: A correlated subquery
SELECT NULL::text AS code, NULL::text AS food_subgroup, NULL::float8 AS sugars WHERE false;
