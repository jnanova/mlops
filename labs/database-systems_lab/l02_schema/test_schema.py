"""Tests of Lab 2: schema.sql, populate.sql and rejects.py. Run: make test (or python3 test_schema.py).

The test runs schema.sql (up to its first step not yet written), checks each step in turn from the catalogue of
the database, then runs populate.sql the same way and checks the rows, and last offers the rejected products to
the table. It stops at the first step that is still marked TODO.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import rejects  # noqa: E402

conn = labdb.connect()


def columns(table):
    return [r[0] for r in labdb.rows(conn, "SELECT column_name FROM information_schema.columns WHERE table_schema "
                                           "= 'food' AND table_name = %s ORDER BY ordinal_position", (table,))]


def key(table, kind="p"):
    """The columns of the primary key (kind p) or of the unique constraints (kind u) of food.table."""
    return [r[0] for r in labdb.rows(conn, "SELECT array_agg(a.attname ORDER BY k.n) FROM pg_constraint c "
                            "CROSS JOIN LATERAL unnest(c.conkey) WITH ORDINALITY AS k(attnum, n) "
                            "JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum "
                            "WHERE c.conrelid = ('food.' || %s)::regclass AND c.contype = %s GROUP BY c.oid "
                            "ORDER BY 1", (table, kind))]


def fkeys(table):
    """(columns, referenced table, referenced columns) of each foreign key of food.table."""
    q = ("SELECT (SELECT array_agg(a.attname ORDER BY k.n) FROM unnest(c.conkey) WITH ORDINALITY k(attnum, n) "
         "JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.attnum), c.confrelid::regclass::text, "
         "(SELECT array_agg(a.attname ORDER BY k.n) FROM unnest(c.confkey) WITH ORDINALITY k(attnum, n) "
         "JOIN pg_attribute a ON a.attrelid = c.confrelid AND a.attnum = k.attnum) "
         "FROM pg_constraint c WHERE c.conrelid = ('food.' || %s)::regclass AND c.contype = 'f' ORDER BY 1")
    return [(tuple(a), t, tuple(b)) for a, t, b in labdb.rows(conn, q, (table,))]


def refuses(sql, state="23514"):
    st, _ = labdb.sqlstate(conn, sql)
    return st == state


def accepts(sql):
    ok = labdb.sqlstate(conn, sql) == (None, None)
    conn.rollback()                        # the row was only a probe: it is not kept
    return ok


labdb.script_until_todo(conn, "schema.sql")
check_eq(columns("food_subgroup"), ["subgroup_name", "group_name"], "the given table food_subgroup")

# 2.1
labdb.done("schema.sql", "2.1")
check_eq(columns("brand"), ["brand_key", "brand_name"], "the columns of brand")
check_eq(key("brand"), [["brand_key"]], "the primary key of brand")
check(refuses("INSERT INTO food.brand VALUES ('Amul', 'Amul')"), "a key with capitals is refused")
check(refuses("INSERT INTO food.brand VALUES ('amul', NULL)", "23502"), "a brand needs a name")
conn.rollback()

# 2.2
labdb.done("schema.sql", "2.2")
cols = columns("product")
check_eq(len(cols), 31, "the number of columns of product")
check(cols[:4] == ["code", "product_name", "brand", "brand_key"] and "categories_tags" not in cols
      and "labels_tags" not in cols and "additives_tags" not in cols, "product keeps no packed lists")
check_eq(key("product"), [["code"]], "the primary key of product")
fk = fkeys("product")
check((("brand_key",), "food.brand", ("brand_key",)) in fk, "product.brand_key refers to brand")
check((("food_group", "food_subgroup"), "food.food_subgroup", ("group_name", "subgroup_name")) in fk,
      "the composite foreign key (food_group, food_subgroup)")
base = ("INSERT INTO food.product (code, energy_kcal, energy_source, energy_mismatch, fat, carbohydrates, protein, "
        "barcode_valid, possible_duplicate, created, last_modified, %s) VALUES ('8900000000017', 100, 'kcal', "
        "false, 1, 1, 1, false, false, '2025-01-01', '2025-01-02', %s)")
check(refuses(base % ("nova_group", "5")), "NOVA group 5 is refused")
check(refuses(base % ("nutriscore_grade", "'f'")), "Nutri-Score grade f is refused")
check(refuses(base % ("quantity_value", "500")), "a pack size without its unit is refused")
check(accepts(base % ("quantity_value, quantity_unit", "500, 'g'")), "a pack size with its unit")
check(refuses(base % ("food_group, food_subgroup", "'Beverages', 'Biscuits and cakes'"), "23503"),
      "a subgroup of another group is refused")
conn.rollback()

# 2.3
labdb.done("schema.sql", "2.3")
names = [r[0] for r in labdb.rows(conn, "SELECT conname FROM pg_constraint WHERE conrelid = 'food.product'::regclass "
                                        "AND conname LIKE 'rule_%' ORDER BY 1")]
check_eq(names, ["rule_energy", "rule_parts", "rule_range", "rule_sum"], "the four rules, named")
check(refuses(base % ("sugars", "1.6")), "sugars 1.6 g with carbohydrates 1 g break rule_parts")
check(accepts(base % ("sugars", "1.5")), "1.5 g is within the tolerance of 0.5 g")
conn.rollback()

# 2.4, 2.5
labdb.done("schema.sql", "2.4")
check_eq(key("additive"), [["tag"]], "the primary key of additive")
check_eq(key("product_additive"), [["code", "tag"]], "a product lists an additive once")
check_eq(sorted(t for _, t, _ in fkeys("product_additive")), ["food.additive", "food.product"], "two foreign keys")
labdb.done("schema.sql", "2.5")
check_eq(key("ingredient"), [["code", "rank"]], "an ingredient is found by its product and its rank")
check_eq(key("product_label"), [["code", "label"]], "the primary key of product_label")
check_eq(len(labdb.rows(conn, "SELECT 1 FROM information_schema.tables WHERE table_schema = 'food'")), 11,
         "eleven tables")
conn.rollback()

# 2.6 to 2.8: populate.sql
labdb.script_until_todo(conn, "populate.sql")
labdb.done("populate.sql", "2.6")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM food.brand"), 2720, "one row per brand key")
check_eq(labdb.scalar(conn, "SELECT brand_name FROM food.brand WHERE brand_key = 'amul'"), "Amul",
         "the spelling of amul written most often")
labdb.done("populate.sql", "2.7")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM food.product"), 10600, "every product of the release")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM food.product WHERE food_group IS NOT NULL AND food_subgroup IS "
                            "NULL"), 13, "13 products with a group but no subgroup")
labdb.done("populate.sql", "2.8")
want = {"additive": 319, "product_additive": 17002, "ingredient": 48013, "product_label": 8927,
        "category": 1227, "category_parent": 1538, "product_category": 36748}
for t, n in want.items():
    check_eq(labdb.scalar(conn, "SELECT count(*) FROM food.%s" % t), n, "rows of " + t)
conn.rollback()

# 2.9
got = rejects.try_rejected(conn)
check_eq(len(got), 596, "every rejected product offered")
refused, right, accepted = rejects.agreement(conn, got)
check_eq((refused, accepted), (596, 0), "every rejected product refused")
check_eq(right, 596, "each by a constraint named after a rule that the product breaks")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM food.product"), 10600, "and none of them kept")
report("test_schema")
