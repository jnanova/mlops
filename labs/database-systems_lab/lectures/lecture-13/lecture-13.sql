-- Lecture 13: Functions, triggers and privileges
-- To run this file, type in a terminal in its folder:
--     python3 ../../common/db.py start release food shop vector
--     python3 ../../common/db.py psql -f lecture-13.sql
SET client_min_messages TO warning;
DROP SCHEMA IF EXISTS demo CASCADE;
CREATE SCHEMA demo;
CREATE EXTENSION IF NOT EXISTS pageinspect;
CREATE EXTENSION IF NOT EXISTS pgstattuple;
CREATE EXTENSION IF NOT EXISTS pg_buffercache;
SET search_path TO demo, food, public;

-- 1. Query
CREATE FUNCTION kcal_from_label(f float8, c float8, p float8) RETURNS float8
LANGUAGE sql IMMUTABLE AS $$ SELECT 9 * f + 4 * c + 4 * p $$;

-- 2. Query
CREATE FUNCTION nova_label(n smallint) RETURNS text LANGUAGE plpgsql IMMUTABLE AS $$
BEGIN
    IF n IS NULL THEN RETURN 'unknown';
    ELSIF n = 4 THEN RETURN 'ultra-processed';
    ELSE RETURN 'processed or less';
    END IF;
END $$;

-- 3. A function, a trigger that keeps an audit, and a role with fewer rights
CREATE FUNCTION demo.kcal(f float8, c float8, p float8) RETURNS float8
LANGUAGE sql IMMUTABLE AS $$ SELECT 9 * f + 4 * c + 4 * p $$;
SELECT product_name, energy_kcal, round(demo.kcal(fat, carbohydrates, protein)) AS from_label
FROM product WHERE code IN ('8901058000191', '8901262152631');
CREATE TABLE demo.price (code text PRIMARY KEY, rupees numeric(8, 2) NOT NULL CHECK (rupees > 0));
CREATE TABLE demo.price_log (code text, old_rupees numeric(8, 2), new_rupees numeric(8, 2));
CREATE FUNCTION demo.log_price() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.rupees IS DISTINCT FROM OLD.rupees THEN
        INSERT INTO demo.price_log VALUES (OLD.code, OLD.rupees, NEW.rupees);
    END IF;
    RETURN NULL;
END $$;
CREATE TRIGGER log_price AFTER UPDATE ON demo.price FOR EACH ROW EXECUTE FUNCTION demo.log_price();
INSERT INTO demo.price VALUES ('101', 40), ('102', 25);
UPDATE demo.price SET rupees = rupees * 1.10;
UPDATE demo.price SET rupees = rupees WHERE code = '101';
SELECT * FROM demo.price_log ORDER BY code;
-- a role that may read prices but not change them
CREATE ROLE demo_clerk;
GRANT USAGE ON SCHEMA demo TO demo_clerk;
GRANT SELECT ON demo.price TO demo_clerk;
SET ROLE demo_clerk;
SELECT count(*) AS prices_seen FROM demo.price;
UPDATE demo.price SET rupees = 1;
RESET ROLE;
DROP OWNED BY demo_clerk;
DROP ROLE demo_clerk;
