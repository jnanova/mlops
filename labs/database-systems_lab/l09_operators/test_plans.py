"""Tests of Lab 9, part 2: plans.py and revenue.sql. Run: make test."""
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import plans  # noqa: E402

conn = labdb.connect()
SORT = "SELECT * FROM shop.sale ORDER BY price_paise, sale_id"
m, used, kind = plans.sort_report(conn, SORT, "4MB")
check_eq((m, kind), ("external merge", "Disk"), "a million rows with work_mem 4MB: sorted on disk")
check(used > 10000, "  using %d kB of disk" % used)
m, used, kind = plans.sort_report(conn, "SELECT * FROM food.brand ORDER BY brand_name", "4MB")
check_eq((m, kind), ("quicksort", "Memory"), "2720 brands: quicksort in memory")
JOIN = ("SELECT count(*) FROM shop.sale s JOIN food.product p ON p.code = s.code")
b_small, mem = plans.hash_report(conn, JOIN + " WHERE p.food_group IS NOT NULL", "64kB")
b_big, mem2 = plans.hash_report(conn, JOIN + " WHERE p.food_group IS NOT NULL", "64MB")
check(b_small > 1 and b_big == 1, "hash batches: %d with work_mem 64kB, 1 with 64MB" % b_small)
check(mem <= 64 * 2 and mem2 > mem, "  peak memory %d kB and %d kB" % (mem, mem2))

got, cols = labdb.query_file(conn, "revenue.sql")
d = labdb.df(conn, "SELECT p.food_group, st.kind, s.qty, s.price_paise FROM shop.sale s JOIN food.product p USING "
                   "(code) JOIN shop.store st USING (store_id)")
conn.rollback()
d["food_group"] = d.food_group.fillna("unknown")
d["paise"] = d.qty * d.price_paise
g = d.groupby(["food_group", "kind"]).agg(sales=("qty", "size"), paise=("paise", "sum")).reset_index()
want = [(r.food_group, r.kind, int(r.sales), (Decimal(int(r.paise)) / 100).quantize(Decimal("0.01"), ROUND_HALF_UP))
        for r in g.itertuples()]
check_eq(cols, ["food_group", "kind", "sales", "rupees"], "the columns")
check_eq(len(got), len(want), "one row per group and kind")
check_eq(got, want, "the takings")
check_eq(sum(r[2] for r in got), 1000000, "every sale counted once")
report("test_plans")
