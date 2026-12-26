-- w2_ranks.sql (Lab 4): the brands by their number of products, with the three ways of numbering rows. Columns
-- brand_name, products, row_number, rank, dense_rank, for the 15 brands with the most products (most first, ties
-- by name). ROW_NUMBER numbers tied rows in any order unless its ORDER BY breaks the tie: give it the name too.
-- TODO 4.2: ROW_NUMBER, RANK and DENSE_RANK on ties
SELECT NULL::text AS brand_name, NULL::bigint AS products, NULL::bigint AS row_number, NULL::bigint AS rank, NULL::bigint AS dense_rank WHERE false;
