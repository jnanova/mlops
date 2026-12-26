"""Tests of Lab 5: app.py and server.sql. Run: make test (or python3 test_app.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import app  # noqa: E402

conn = labdb.connect()

# 5.1
r = app.search(conn, "haldiram's")
check(len(r) >= 1 and all("haldiram's" in n.lower() for _, n in r), "a word with an apostrophe works")
check_eq(r, sorted(r), "sorted by code")
evil = "' OR 1 = 1 --"
check_eq(len(app.search(conn, evil)), 0, "an injection is only a strange word: nothing found")
check_eq(len(app.search_unsafe(conn, evil)), 10600, "(the unsafe search returns every product)")
conn.rollback()
check_eq(len(app.search(conn, "Paneer")), labdb.scalar(conn, "SELECT count(*) FROM food.product WHERE product_name "
                                                              "ILIKE '%paneer%'"), "the case does not matter")

rows = labdb.rows(conn, "SELECT code, rank, ingredient, percent FROM food.ingredient ORDER BY code, rank")
conn.rollback()
# 5.2
app.make_copy_table(conn)
app.insert_many(conn, rows[:5000])
check_eq(conn.info.transaction_status.name, "IDLE", "executemany committed: no transaction left open")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l05.ingredient_copy"), 5000, "5000 rows")
conn.rollback()
# 5.3
app.make_copy_table(conn)
app.copy_rows(conn, rows)
check_eq(labdb.rows(conn, "SELECT count(*), sum(rank), count(percent) FROM l05.ingredient_copy"),
         labdb.rows(conn, "SELECT count(*), sum(rank), count(percent) FROM food.ingredient"), "COPY: every row")
conn.rollback()
# 5.4
app.make_copy_table(conn)
bad = rows[:100] + [(rows[0][0], 999, None, None)] + rows[100:200]
check_eq(app.load_all_or_nothing(conn, bad), "23502", "a row without an ingredient is refused (NOT NULL)")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l05.ingredient_copy"), 0, "and none of the 201 rows stays")
conn.rollback()
check_eq(app.load_all_or_nothing(conn, rows[:200]), None, "a good batch")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l05.ingredient_copy"), 200, "goes in whole")
conn.rollback()
# 5.5
fast = app.brand_counts(conn)
check_eq(fast, app.brand_counts_n_plus_1(conn), "one query gives the same list as 2721")
check_eq(len(fast), 2720, "one row per brand")

# 5.6, 5.7
labdb.script_until_todo(conn, "server.sql")
labdb.done("server.sql", "5.6")
code = labdb.scalar(conn, "SELECT min(code) FROM l05.product_copy")
labdb.rows(conn, "UPDATE l05.product_copy SET last_modified = '2000-01-01' WHERE code = %s RETURNING code", (code,))
lm = labdb.scalar(conn, "SELECT last_modified FROM l05.product_copy WHERE code = %s", (code,))
check(lm.year >= 2026, "the BEFORE trigger set last_modified to now()")
labdb.rows(conn, "UPDATE l05.product_copy SET nova_group = 3 WHERE nova_group = 4 AND code < '8901' RETURNING 1")
n = labdb.scalar(conn, "SELECT count(*) FROM food.product WHERE nova_group = 4 AND code < '8901'")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l05.audit WHERE old_nova = 4 AND new_nova = 3"), n,
         "one audit row per product whose NOVA group changed")
labdb.rows(conn, "UPDATE l05.product_copy SET product_name = product_name WHERE code < '0001' RETURNING 1")
check_eq(labdb.scalar(conn, "SELECT count(*) FROM l05.audit"), n, "no audit row when the NOVA group did not change")
conn.rollback()
labdb.done("server.sql", "5.7")
check_eq(labdb.scalar(conn, "SELECT l05.energy_ratio(10, 50, 10, 330)"), labdb.scalar(conn, "SELECT 1.000::numeric"),
         "9 x 10 + 4 x 50 + 4 x 10 = 330 kcal")
check_eq(labdb.scalar(conn, "SELECT l05.energy_ratio(1, 1, 1, 0)"), None, "no division by zero")
med = labdb.scalar(conn, "SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY l05.energy_ratio(fat, carbohydrates, "
                         "protein, energy_kcal)) FROM food.product")
check(0.9 < med < 1.1, "on the labels, the ratio is close to 1 (median %.3f)" % med)
conn.rollback()
report("test_app")
