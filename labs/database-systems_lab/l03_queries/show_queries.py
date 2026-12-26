"""show_queries.py (Lab 3): the ten queries, each with the number of rows it returns, the first rows, and the time
the server took (from EXPLAIN ANALYZE)."""
import glob
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402


def first_row(cols, row, width=58):
    """The row as column=value, as many whole columns as fit in width (then ", ..."), so that a line fits the page."""
    parts = ["%s=%s" % (c, v) for c, v in zip(cols, row)]
    text = ", ".join(parts)
    while len(text) > width and len(parts) > 1:
        parts.pop()
        text = ", ".join(parts) + ", ..."
    return text if len(text) <= width else text[:width - 4] + " ..."


conn = labdb.connect()
print("%-15s %4s %7s  %s" % ("query", "rows", "ms", "first row"))
for f in sorted(glob.glob("q*.sql")):
    if f == "q07_sweet.sql":
        continue                                   # timed below, against a version without the correlation
    if labdb.todos(f):
        print("%-15s not written yet" % f)
        continue
    rows, cols = labdb.query_file(conn, f)
    sql = labdb.read(f).strip().rstrip(";")
    plan = labdb.rows(conn, "EXPLAIN (ANALYZE, FORMAT JSON) " + sql)[0][0][0]
    conn.rollback()
    print("%-15s %4d %7.1f  %s" % (f, len(rows), plan["Execution Time"], first_row(cols, rows[0]) if rows else "-"))

# the correlated subquery of q07 computes the average of a subgroup once for every product; computing each average
# once, in a derived table, and joining gives the same rows
once = """SELECT p.code, p.food_subgroup, p.sugars
FROM food.product AS p
JOIN (SELECT food_subgroup, avg(sugars) AS a FROM food.product GROUP BY food_subgroup) AS g USING (food_subgroup)
WHERE p.sugars > 2 * g.a ORDER BY p.code"""
if not labdb.todos("q07_sweet.sql"):
    import time
    t0 = time.perf_counter()
    r1, _ = labdb.query_file(conn, "q07_sweet.sql")
    t1 = time.perf_counter()
    r2 = labdb.rows(conn, once)
    t2 = time.perf_counter()
    conn.rollback()
    print()
    print("q07 correlated: %.0f ms; each average once and a join: %.1f ms; same %d rows: %s"
          % ((t1 - t0) * 1e3, (t2 - t1) * 1e3, len(r1), r1 == r2))
