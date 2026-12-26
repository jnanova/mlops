"""Tests of Lab 13, part 1: docs.sql, vegetarian.sql and ingredients.sql, against the normalised tables.
Run: make test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import docs  # noqa: E402

conn = labdb.connect()
docs.build(conn)
labdb.done("docs.sql", "13.1")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l13.doc"), 10600, "one document per product")
d = labdb.scalar(conn, "SELECT doc FROM l13.doc WHERE code = (SELECT code FROM food.product_additive GROUP BY code "
                       "ORDER BY count(*) DESC, code LIMIT 1)")
check_eq(sorted(d), sorted(["code", "name", "brand", "group", "nova", "nutrients", "additives", "labels",
                            "ingredients"]), "the keys of a document")
check_eq(sorted(d["nutrients"]), ["energy_kcal", "fat", "protein", "salt", "sugars"], "the nutrients")
tags = [r[0] for r in labdb.rows(conn, "SELECT tag FROM food.product_additive WHERE code = %s ORDER BY tag",
                                 (d["code"],))]
check_eq([a["tag"] for a in d["additives"]], tags, "its additives, in order of tag")
check_eq(sorted(d["additives"][0]), ["class", "e_number", "tag"], "each additive: tag, e_number, class")
ing = [r[0] for r in labdb.rows(conn, "SELECT ingredient FROM food.ingredient WHERE code = %s ORDER BY rank",
                                (d["code"],))]
check_eq(d["ingredients"], ing, "its ingredients, in order of rank")
n = labdb.rows(conn, "SELECT sum(jsonb_array_length(doc->'additives')), sum(jsonb_array_length(doc->'labels')), "
                     "sum(jsonb_array_length(doc->'ingredients')), count(*) FILTER (WHERE doc->'labels' = '[]') "
                     "FROM l13.doc")[0]
want = labdb.rows(conn, "SELECT (SELECT count(*) FROM food.product_additive), (SELECT count(*) FROM "
                        "food.product_label), (SELECT count(*) FROM food.ingredient), (SELECT count(*) FROM "
                        "food.product p WHERE NOT EXISTS (SELECT 1 FROM food.product_label l WHERE l.code = p.code))")
check_eq(tuple(n), tuple(want[0]), "every additive, label and ingredient is in a document; [] when there is none")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l13.doc d JOIN food.product p USING (code) LEFT JOIN food.brand b "
                            "USING (brand_key) WHERE d.doc->>'brand' IS DISTINCT FROM b.brand_name "
                            "OR (d.doc->>'nova')::int IS DISTINCT FROM p.nova_group"), 0, "brand and NOVA group")
conn.rollback()
labdb.done("docs.sql", "13.2")
idx = labdb.scalar(conn, "SELECT indexdef FROM pg_indexes WHERE schemaname = 'l13' AND indexname = 'doc_gin'")
conn.rollback()
check(idx is not None and "gin (doc jsonb_path_ops)" in idx, "the GIN index with jsonb_path_ops")

got, cols = labdb.query_file(conn, "vegetarian.sql")
want = labdb.rows(conn, "SELECT coalesce(p.food_group, 'unknown'), count(*) FROM food.product p WHERE EXISTS "
                        "(SELECT 1 FROM food.product_label l WHERE l.code = p.code AND l.label = 'vegetarian') AND "
                        "EXISTS (SELECT 1 FROM food.product_additive pa JOIN food.additive a USING (tag) WHERE "
                        "pa.code = p.code AND a.additive_class = 'emulsifier') GROUP BY 1 ORDER BY 2 DESC, 1")
conn.rollback()
check_eq(cols, ["group", "products"], "the columns")
check_eq(got, [tuple(r) for r in want], "the same counts as from the tables")
sql = labdb.read("vegetarian.sql")
sql = "\n".join(l for l in sql.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
cur = conn.cursor()
cur.execute("SET enable_seqscan = off")
p = docs.plan(conn, sql)
cur.execute("RESET enable_seqscan")
conn.commit()
check(("Bitmap Index Scan", "doc_gin") in p, "the GIN index can answer it (with sequential scans off): %s" % p)

got, cols = labdb.query_file(conn, "ingredients.sql")
want = labdb.rows(conn, "SELECT ingredient, count(DISTINCT code) FROM food.ingredient GROUP BY 1 ORDER BY 2 DESC, 1 "
                        "LIMIT 10")
conn.rollback()
check_eq(cols, ["ingredient", "documents"], "the columns")
check_eq(got, [tuple(r) for r in want], "the ten most named ingredients")
report("test_docs")
