"""Tests of Lab 8, part 2: indexes.sql, index.py and covering.sql. Run: make test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import index  # noqa: E402

conn = labdb.connect()
index.prepare(conn)
labdb.done("indexes.sql", "8.7")
idx = dict(labdb.rows(conn, "SELECT indexname, indexdef FROM pg_indexes WHERE schemaname = 'l08'"))
conn.rollback()
check_eq(sorted(idx), ["sale_day", "sale_day_brin", "sale_pkey", "sale_price", "sale_store_day"], "the indexes")
check("USING btree (day)" in idx["sale_day"] and "USING brin (day)" in idx["sale_day_brin"], "B-tree and BRIN on day")
check("USING btree (price_paise)" in idx["sale_price"], "a B-tree on price_paise")
check("(store_id, day) INCLUDE (qty)" in idx["sale_store_day"], "(store_id, day) INCLUDE (qty)")
size = dict(labdb.rows(conn, "SELECT c.relname, pg_relation_size(c.oid) FROM pg_class c JOIN pg_namespace n ON "
                             "n.oid = c.relnamespace WHERE n.nspname = 'l08'"))
conn.rollback()
check(size["sale_day_brin"] * 100 < size["sale_day"], "the BRIN index is less than 1%% of the B-tree's size")

# 8.6
p = index.plan_nodes(conn, "SELECT * FROM l08.sale WHERE sale_id = 42")
check_eq(p, [("Index Scan", "sale_pkey")], "one row by its key: an Index Scan of the primary key")
p = index.plan_nodes(conn, "SELECT count(*) FROM l08.sale")
check(p[0][0] in ("Aggregate", "Finalize Aggregate") and p[-1][0] in ("Seq Scan", "Parallel Seq Scan",
                                                                      "Index Only Scan"), "count(*): %s" % p)
p = index.plan_nodes(conn, "SELECT * FROM l08.sale WHERE price_paise = 12345")
check(any(n == "sale_price" for _, n in p), "a price: sale_price is used (%s)" % p)

# 8.8
got, cols = labdb.query_file(conn, "covering.sql")
want = labdb.rows(conn, "SELECT date_trunc('month', day)::date, sum(qty) FROM shop.sale WHERE store_id = 7 AND "
                        "extract(quarter FROM day) = 1 GROUP BY 1 ORDER BY 1")
conn.rollback()
check_eq(cols, ["month", "items"], "the columns")
check_eq(got, [tuple(r) for r in want], "the three months")
sql = labdb.read("covering.sql").split("--@end")[0] if "--@end" in labdb.read("covering.sql") else \
    labdb.read("covering.sql")
sql = "\n".join(l for l in sql.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
p = index.plan_nodes(conn, sql)
check(("Index Only Scan", "sale_store_day") in p, "answered by an Index Only Scan of sale_store_day (%s)" % p)
report("test_index")
