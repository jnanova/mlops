"""Tests of Lab 13, part 2: star.py, olap.sql and rollup.sql, on PostgreSQL and on DuckDB. Run: make test."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import pandas as pd  # noqa: E402
import star  # noqa: E402

conn = labdb.connect()
# 13.8
check_eq(star.sizes([1, 1, 1, 2, 2, 3, 3, 3, 3], 4), {"plain": 36, "dictionary": 12 + 3, "runs": 24},
         "nine values, three distinct, three runs")
check_eq(star.sizes(["x"] * 10, 8), {"plain": 80, "dictionary": 8 + 2, "runs": 12}, "one value: 1 bit each")
rng = random.Random(402)
v = [rng.randrange(300) for _ in range(1000)]
d = len(set(v))
check_eq(star.sizes(v, 4)["dictionary"], d * 4 + math.ceil(1000 * math.ceil(math.log2(d)) / 8), "random values")

# 13.7
folder = os.path.join("out", "star")
got = star.export(conn, folder)
check_eq(sorted(got), ["calendar", "product", "sale", "store"], "four files")
check(all(os.path.exists(os.path.join(folder, n + ".parquet")) for n in got), "on disk")
import pyarrow.parquet as pq  # noqa: E402
t = pq.read_table(os.path.join(folder, "sale.parquet"))
check_eq((t.num_rows, t.column_names), (1000000, ["sale_id", "day", "store_id", "code", "qty", "price_paise"]),
         "the fact table: a million rows")
check_eq(pq.ParquetFile(os.path.join(folder, "sale.parquet")).metadata.row_group(0).column(0).compression, "ZSTD",
         "compressed with zstd")
check(got["sale"] < 20 * 2 ** 20, "the sales in %.1f MB of Parquet" % (got["sale"] / 2 ** 20))

# 13.5, 13.6 on both engines
con = star.duck(folder)
pg_rows, pg_cols = labdb.query_file(conn, "olap.sql")
dk_rows, dk_cols = star.run_sql(con, "olap.sql")
s = labdb.df(conn, "SELECT s.qty, s.price_paise, c.month, p.food_group FROM shop.sale s JOIN shop.store st USING "
                   "(store_id) JOIN shop.calendar c USING (day) JOIN food.product p USING (code) WHERE st.kind = "
                   "'supermarket'")
conn.rollback()
s["food_group"] = s.food_group.fillna("unknown")
s["paise"] = s.qty.astype("int64") * s.price_paise
g = s.groupby(["month", "food_group"]).paise.sum().reset_index()
want = [(int(r.month), r.food_group, int(r.paise)) for r in g.itertuples()]
check_eq(pg_cols, ["month", "food_group", "paise"], "the columns")
check_eq([(int(a), b, int(c)) for a, b, c in pg_rows], want, "PostgreSQL: the takings by month and group")
check_eq([(int(a), b, int(c)) for a, b, c in dk_rows], want, "DuckDB on the Parquet files: the same")
pg_rows, pg_cols = labdb.query_file(conn, "rollup.sql")
dk_rows, dk_cols = star.run_sql(con, "rollup.sql")
s = labdb.df(conn, "SELECT st.kind, c.is_weekend FROM shop.sale s JOIN shop.store st USING (store_id) JOIN "
                   "shop.calendar c USING (day)")
conn.rollback()
want = []
for kind in sorted(s.kind.unique()):
    for w in (False, True):
        want.append((kind, w, int(((s.kind == kind) & (s.is_weekend == w)).sum()), 0))
    want.append((kind, None, int((s.kind == kind).sum()), 1))
want.append((None, None, len(s), 3))
check_eq(pg_cols, ["kind", "is_weekend", "sales", "level"], "the columns")
check_eq([tuple(r) for r in pg_rows], want, "PostgreSQL: details, subtotals and the total")
check_eq([(a, b, int(c), int(d)) for a, b, c, d in dk_rows], want, "DuckDB: the same")
report("test_star")
