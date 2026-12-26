-- q05_unknown.sql (Lab 3): three-valued logic. One row: above (products with sugars > 10), not_above (products for
-- which NOT (sugars > 10) is true), unknown (those for which it is neither: sugars is NULL) and total. The first
-- three add up to the fourth.
-- TODO 3.5: TRUE, FALSE and UNKNOWN: a condition on a missing value
SELECT NULL::bigint AS above, NULL::bigint AS not_above, NULL::bigint AS unknown, NULL::bigint AS total WHERE false;
