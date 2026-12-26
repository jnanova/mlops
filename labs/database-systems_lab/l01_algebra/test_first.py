"""Tests of q1_counts.sql and q2_vegan.sql (Lab 1). Run: make test (or python3 test_first.py)."""
import gzip
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import ra  # noqa: E402

conn = labdb.connect()
# the answers are counted again from the data files, with Python only, not with SQL
with gzip.open("../data/products_r1.csv.gz", "rt", encoding="utf-8") as f:
    prods = list(csv.DictReader(f))

rows, cols = labdb.query_file(conn, "q1_counts.sql", "1.8")
check_eq(cols, ["products", "brands", "with_nova", "code_is_key"], "the columns of q1")
check_eq(rows, [(len(prods), len({p["brand_key"] for p in prods if p["brand_key"]}),
                 sum(1 for p in prods if p["nova_group"]), True)], "the counts of q1")

rows, cols = labdb.query_file(conn, "q2_vegan.sql", "1.9")
check_eq(cols, ["code", "product_name"], "the columns of q2")
check_eq(rows, sorted(rows), "sorted by code")
v = ra.vegan_no_additive(conn)
check_eq(set(rows), set(v.rows), "the same rows as the expression of the algebra (step 1.7)")
report("test_first")
