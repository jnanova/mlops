-- indexes.sql (Lab 8): a copy of the sales, and four indexes on it. l08.sale is stored in the order of day, as the
-- sales were recorded; price_paise has no relation to that order.
DROP SCHEMA IF EXISTS l08 CASCADE;
CREATE SCHEMA l08;
CREATE TABLE l08.sale AS SELECT * FROM shop.sale;
ALTER TABLE l08.sale ADD PRIMARY KEY (sale_id);
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;

-- Four indexes: sale_day, a B-tree on day; sale_day_brin, a BRIN index on day (one summary for every 128 pages);
-- sale_price, a B-tree on price_paise; and sale_store_day, a B-tree on (store_id, day) that also carries qty in its
-- leaves (INCLUDE), so that a query needing only these three columns can be answered from the index alone.
-- TODO 8.7: Four indexes: B-tree, BRIN, and a composite covering index
