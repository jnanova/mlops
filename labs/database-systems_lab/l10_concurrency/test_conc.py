"""Tests of Lab 10: conc.py and versions.sql, each with two sessions in a fixed schedule. Run: make test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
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


def units(store, code):
    v = labdb.scalar(ctl, conc.GET, (store, code))
    ctl.rollback()
    return v


code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.sell_naive(A, 1, code, 3)), "B": (B, conc.sell_naive(B, 1, code, 3))})
check_eq((r, units(1, code)), ({"A": ("ok", 7), "B": ("ok", 7)}, 7), "(sell_naive loses an update: 10 - 3 - 3 = 7)")

# 10.1
code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.sell_atomic(A, 1, code, 3)), "B": (B, conc.sell_atomic(B, 1, code, 3))})
check_eq((r, units(1, code)), ({"A": ("ok", 7), "B": ("ok", 4)}, 4), "sell_atomic: both sales count")
check("B: waits for a lock" in log, "B's UPDATE waited for A's row lock")
code = reset()
check_eq(sched.finish(conc.sell_atomic(A, 1, code, 11)), None, "not enough units: None")
check_eq(units(1, code), 10, "and nothing changed")

# 10.2
code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.sell_locking(A, 1, code, 3)), "B": (B, conc.sell_locking(B, 1, code, 3))})
check_eq((r, units(1, code)), ({"A": ("ok", 7), "B": ("ok", 4)}, 4), "sell_locking: both sales count")
check_eq(log[:2], ["A: step 1 done", "B: waits for a lock"], "B waited at its read (FOR UPDATE)")

# 10.3
code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.sell_snapshot(A, 1, code, 3)),
                            "B": (B, conc.sell_snapshot(B, 1, code, 3))})
check_eq((r, units(1, code)), ({"A": ("ok", 7), "B": ("error", "40001")}, 7),
         "sell_snapshot: B's update fails with 40001 instead of losing A's sale")

# 10.4
code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.sell_snapshot(A, 1, code, 3)),
                            "B": (B, conc.with_retry(B, lambda: conc.sell_snapshot(B, 1, code, 3)))})
check_eq((r, units(1, code)), ({"A": ("ok", 7), "B": ("ok", (4, 2))}, 4), "with_retry: B succeeds at its 2nd try")
code = reset()
check_eq(sched.finish(conc.with_retry(A, lambda: conc.sell_snapshot(A, 1, code, 3))), (7, 1), "alone: one try")

# 10.5
code = reset(4)
r, log = sched.run("ABABAB", {"A": (A, conc.take_if_enough(A, "REPEATABLE READ", 1, code, 3)),
                              "B": (B, conc.take_if_enough(B, "REPEATABLE READ", 2, code, 3))})
total = units(1, code) + units(2, code)
check_eq((r, total), ({"A": ("ok", True), "B": ("ok", True)}, 2),
         "REPEATABLE READ: both see 8 units, both take 3: 2 are left, the rule is broken (write skew)")
code = reset(4)
r, log = sched.run("ABABAB", {"A": (A, conc.take_if_enough(A, "SERIALIZABLE", 1, code, 3)),
                              "B": (B, conc.take_if_enough(B, "SERIALIZABLE", 2, code, 3))})
total = units(1, code) + units(2, code)
check_eq(sorted(r.values()), [("error", "40001"), ("ok", True)], "SERIALIZABLE: one of them fails with 40001")
check_eq(total, 5, "and the rule holds: 5 units")
code = reset(4)
check_eq(sched.finish(conc.take_if_enough(A, "SERIALIZABLE", 1, code, 4)), False, "8 - 4 < 5: refused")

# 10.6
code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.transfer_naive(A, code, 1, 2, 3)),
                            "B": (B, conc.transfer_naive(B, code, 2, 1, 3))})
check_eq(sorted(map(str, (v[1] for v in r.values()))), ["40P01", "True"], "(transfer_naive in opposite directions: a deadlock)")
code = reset()
r, log = sched.run("ABAB", {"A": (A, conc.transfer_ordered(A, code, 1, 2, 3)),
                            "B": (B, conc.transfer_ordered(B, code, 2, 1, 3))})
check_eq(r, {"A": ("ok", True), "B": ("ok", True)}, "transfer_ordered: no deadlock, both transfers done")
check_eq((units(1, code), units(2, code)), (10, 10), "3 there and 3 back")
check("B: waits for a lock" in log, "B waited for A's locks instead")

# 10.7
code = reset()
ctl.rollback()
xid0 = labdb.scalar(ctl, "SELECT xmin::text::bigint FROM l10.stock LIMIT 1")
ctl.rollback()
labdb.rows(ctl, "UPDATE l10.stock SET units = 9 WHERE store_id = 1 AND code = %s RETURNING 1", (code,))
xid = labdb.scalar(ctl, "SELECT pg_current_xact_id()::text::bigint")
ctl.commit()
got, cols = labdb.query_file(ctl, "versions.sql")
check_eq(cols, ["lp", "lp_flags", "t_xmin", "t_xmax", "t_ctid"], "the columns")
check_eq(len(got), 11, "10 rows, 11 versions")
check_eq(got[0][1:], (1, xid0, xid, "(0,11)"), "the old version: deleted by the UPDATE, pointing to the new one")
check_eq(got[10][1:], (1, xid, 0, "(0,11)"), "the new version: made by the UPDATE, the newest")
check(all(g[2] == xid0 and g[3] == 0 for g in got[1:10]), "the other nine: untouched")
report("test_conc")
