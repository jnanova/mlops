"""show_app.py (Lab 5): the cost of round trips. Loads ingredient rows three ways and counts the products of each
brand two ways, timing each; and shows what the injection does to the unsafe search."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import app  # noqa: E402

conn = labdb.connect()
evil = "' OR 1 = 1 --"
print("search_unsafe(%r) returns %d rows; search returns %d" % (evil, len(app.search_unsafe(conn, evil)),
                                                                 len(app.search(conn, evil))))
conn.rollback()
rows = labdb.rows(conn, "SELECT code, rank, ingredient, percent FROM food.ingredient ORDER BY code, rank")
conn.rollback()
print()
print("loading ingredient rows into l05.ingredient_copy")
print("%-36s %7s %10s %12s" % ("method", "rows", "seconds", "rows/second"))
for name, f, n in [("one INSERT and COMMIT per row", app.insert_each, 2000),
                   ("executemany, one transaction", app.insert_many, len(rows)),
                   ("COPY", app.copy_rows, len(rows))]:
    app.make_copy_table(conn)
    t0 = time.perf_counter()
    f(conn, rows[:n])
    dt = time.perf_counter() - t0
    print("%-36s %7d %10.2f %12.0f" % (name, n, dt, n / dt))
print()
t0 = time.perf_counter()
a = app.brand_counts_n_plus_1(conn)
t1 = time.perf_counter()
b = app.brand_counts(conn)
t2 = time.perf_counter()
print("products per brand: %d + 1 queries %.0f ms; one query %.0f ms; the same answer: %s"
      % (len(a), (t1 - t0) * 1e3, (t2 - t1) * 1e3, a == b))
