"""show_conc.py (Lab 10): the schedules of the lab with their logs, a read repeated under two isolation levels,
eight threads selling from one row at once, and the row versions before and after VACUUM."""
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import conc  # noqa: E402
import sched  # noqa: E402

ctl = labdb.connect()
A, B = labdb.connect(), labdb.connect()
for c in (A, B):
    c.execute("SET deadlock_timeout = '200ms'")
    c.commit()


def reset(units=10):
    labdb.script(ctl, "setup.sql")
    if units != 10:
        labdb.rows(ctl, "UPDATE l10.stock SET units = %s RETURNING 1", (units,))
    ctl.commit()
    return labdb.scalar(ctl, "SELECT min(code) FROM l10.stock")


def stock(code):
    v = labdb.rows(ctl, "SELECT units FROM l10.stock WHERE code = %s ORDER BY store_id", (code,))
    ctl.rollback()
    return [x[0] for x in v]


def show(title, schedule, a, b, units=10):
    code = reset(units)
    r, log = sched.run(schedule, {"A": (A, a(code)), "B": (B, b(code))})
    print("%s, schedule %s" % (title, schedule))
    print("   " + "; ".join(log))
    print("   stock of the product in stores 1 and 2 now: %s" % stock(code))


show("sell_naive, 3 units each", "ABAB", lambda c: conc.sell_naive(A, 1, c, 3), lambda c: conc.sell_naive(B, 1, c, 3))
show("sell_atomic", "ABAB", lambda c: conc.sell_atomic(A, 1, c, 3), lambda c: conc.sell_atomic(B, 1, c, 3))
show("sell_locking", "ABAB", lambda c: conc.sell_locking(A, 1, c, 3), lambda c: conc.sell_locking(B, 1, c, 3))
show("sell_snapshot", "ABAB", lambda c: conc.sell_snapshot(A, 1, c, 3), lambda c: conc.sell_snapshot(B, 1, c, 3))
show("sell_snapshot, B with_retry", "ABAB", lambda c: conc.sell_snapshot(A, 1, c, 3),
     lambda c: conc.with_retry(B, lambda: conc.sell_snapshot(B, 1, c, 3)))
for level in ("REPEATABLE READ", "SERIALIZABLE"):
    show("take_if_enough at %s, 4 + 4 units, 3 from each store" % level, "ABABAB",
         lambda c: conc.take_if_enough(A, level, 1, c, 3), lambda c: conc.take_if_enough(B, level, 2, c, 3), 4)
show("transfer_naive, 1 -> 2 and 2 -> 1", "ABAB", lambda c: conc.transfer_naive(A, c, 1, 2, 3),
     lambda c: conc.transfer_naive(B, c, 2, 1, 3))
show("transfer_ordered, 1 -> 2 and 2 -> 1", "ABAB", lambda c: conc.transfer_ordered(A, c, 1, 2, 3),
     lambda c: conc.transfer_ordered(B, c, 2, 1, 3))


def read_twice(conn, level, store, code):
    with conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL " + level)
        cur.execute(conc.GET, (store, code))
        first = cur.fetchone()[0]
        yield
        cur.execute(conc.GET, (store, code))
        second = cur.fetchone()[0]
    conn.commit()
    return first, second


print()
for level in ("READ COMMITTED", "REPEATABLE READ"):
    code = reset()
    r, log = sched.run("ABBA", {"A": (A, read_twice(A, level, 1, code)), "B": (B, conc.sell_atomic(B, 1, code, 3))})
    print("A reads the units twice at %s while B sells 3 in between: A saw %s" % (level, r["A"][1]))

# eight threads selling one unit at a time from one row
print()
N_THREADS, SALES = 8, 25


def contend(make):
    code = reset()
    labdb.rows(ctl, "UPDATE l10.stock SET units = 1000 WHERE store_id = 1 AND code = %s RETURNING 1", (code,))
    ctl.commit()
    conns = [labdb.connect() for _ in range(N_THREADS)]
    tries = []
    errors = []

    def work(c):
        for _ in range(SALES):
            try:
                v = sched.finish(make(c, code))
            except Exception as e:                  # noqa: BLE001
                errors.append(type(e).__name__)
                c.rollback()
                continue
            tries.append(v[1] if isinstance(v, tuple) else 1)
    t0 = time.perf_counter()
    ts = [threading.Thread(target=work, args=(c,)) for c in conns]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    dt = time.perf_counter() - t0
    for c in conns:
        c.close()
    left = stock(code)[0]
    return dt, 1000 - N_THREADS * SALES, left, sum(tries) - len(tries), len(errors)


print("%d threads, %d sales of 1 unit each, from one row holding 1000 units" % (N_THREADS, SALES))
print("%-26s %8s %7s %7s %8s %7s" % ("method", "seconds", "should", "left", "retries", "failed"))
res = []
for name, make in (("sell_naive", lambda c, k: conc.sell_naive(c, 1, k, 1)),
                   ("sell_atomic", lambda c, k: conc.sell_atomic(c, 1, k, 1)),
                   ("sell_locking", lambda c, k: conc.sell_locking(c, 1, k, 1)),
                   ("sell_snapshot with_retry", lambda c, k: conc.with_retry(c, lambda: conc.sell_snapshot(c, 1, k, 1),
                                                                             50))):
    dt, should, left, retries, failed = contend(make)
    res.append((name, dt, left - should, retries))
    print("%-26s %8.2f %7d %7d %8d %7d" % (name, dt, should, left, retries, failed))
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(1, 3, figsize=(10, 3.0))
names = [r[0].replace(" with_retry", "\n+ retry") for r in res]
for ax, k, title in zip(axes, (1, 2, 3), ("seconds", "sales lost", "retries")):
    ax.bar(names, [r[k] for r in res], color=[labplot.PALETTE[3]] + [labplot.PALETTE[0]] * 3)
    ax.set_title(title)
    ax.tick_params(axis="x", labelsize=7)
    ax.grid(axis="x", visible=False)
print("saved", labplot.save(fig, "lab10_contention"))

# MVCC: versions, and VACUUM
print()
code = reset()
for v in (9, 8, 7):
    labdb.rows(ctl, "UPDATE l10.stock SET units = %s WHERE store_id = 1 AND code = %s RETURNING 1", (v, code))
    ctl.commit()
rows, cols = labdb.query_file(ctl, "versions.sql")
print("after three updates of one row, page 0 holds %d versions of 10 rows:" % len(rows))
for r in rows[:1] + rows[10:]:
    print("   lp %2d  flags %d  xmin %d  xmax %d  ctid %s" % r)
dead = labdb.scalar(ctl, "SELECT dead_tuple_count FROM pgstattuple('l10.stock')")
ctl.commit()
ctl.autocommit = True
ctl.execute("VACUUM l10.stock")
ctl.autocommit = False
rows, cols = labdb.query_file(ctl, "versions.sql")
print("dead versions before VACUUM: %d; after VACUUM, the line pointers of that row:" % dead)
for r in rows[:1] + rows[10:]:
    print("   lp %2d  flags %d  xmin %s  xmax %s  ctid %s" % r)
