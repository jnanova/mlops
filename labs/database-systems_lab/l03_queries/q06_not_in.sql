-- q06_not_in.sql (Lab 3): products whose brand makes no NOVA 1 product, counted twice: with NOT IN and with NOT
-- EXISTS. One row: not_in, not_exists. Some products of NOVA group 1 have no brand (brand_key IS NULL). Count only
-- products that have a brand.
-- TODO 3.6: NOT IN against NOT EXISTS when the subquery holds a NULL
SELECT NULL::bigint AS not_in, NULL::bigint AS not_exists WHERE false;
