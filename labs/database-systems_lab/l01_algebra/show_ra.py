"""show_ra.py (Lab 1): the expression of step 1.7, one operator at a time, with the size of each intermediate
result, and the same query in SQL."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import ra  # noqa: E402

conn = labdb.connect()
labels = ra.from_sql(conn, "SELECT code, label FROM release.labels")
additives = ra.from_sql(conn, "SELECT code, tag FROM release.additives")
products = ra.from_sql(conn, "SELECT code, product_name FROM release.products")
steps = []
s1 = ra.select(labels, lambda t: t["label"] == "vegan")
steps.append(("sigma_{label = 'vegan'}(Labels)", s1))
s2 = ra.project(s1, ["code"])
steps.append(("pi_code(...)", s2))
s3 = ra.project(additives, ["code"])
steps.append(("pi_code(Additives)", s3))
s4 = ra.difference(s2, s3)
steps.append(("vegan - with additives", s4))
s5 = ra.natural_join(s4, products)
steps.append(("... |x| Products", s5))
print("%-36s %7s" % ("relation", "rows"))
for name, r in [("Labels", labels), ("Additives", additives), ("Products", products)] + steps:
    print("%-36s %7d" % (name, len(r)))
print()
print("the first five rows of the answer:")
for t in s5.dicts()[:5]:
    print("  %s  %s" % (t["code"], t["product_name"]))
t0 = time.perf_counter()
ra.vegan_no_additive(conn)
t1 = time.perf_counter()
rows, _ = labdb.query_file(conn, "q2_vegan.sql")
t2 = time.perf_counter()
print()
print("the same rows from SQL: %s (%d rows)" % (set(rows) == set(s5.rows), len(rows)))
print("time: algebra in Python %.0f ms (with reading the tables), SQL %.0f ms" % ((t1 - t0) * 1e3, (t2 - t1) * 1e3))
