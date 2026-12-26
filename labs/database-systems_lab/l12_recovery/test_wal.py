"""Tests of Lab 12: wal.py. The main test crashes a store after every event of random workloads and checks that
recovery gives exactly the values of the committed transactions. Run: make test."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import wal  # noqa: E402


def truth(events, committed):
    """The values that the committed transactions wrote, the last write of each key winning."""
    v = {}
    for e in events:
        if e[0] == "put" and e[1] in committed:
            v[e[2]] = e[3]
    return v


# 12.1, 12.2
d = wal.Disk()
s = wal.Store(d)
s.begin(1)
s.update(1, "a", "x")
s.update(1, "a", "y")
check_eq([(r["type"], r.get("old"), r.get("new")) for r in s.buf], [("BEGIN", None, None), ("UPDATE", None, "x"),
                                                                  ("UPDATE", "x", "y")], "two UPDATE records")
check_eq((s.get("a"), s.lsn_of["a"], s.active[1], d.log), ("y", 3, [2, 3], []), "the cache; nothing on disk yet")
s.commit(1)
check_eq([r["type"] for r in d.log], ["BEGIN", "UPDATE", "UPDATE", "COMMIT"], "commit flushed the log")
check_eq((d.data, s.active), ({}, {}), "but not the value: no force")
# 12.3
s.begin(2)
s.update(2, "a", "z")
s.update(2, "b", "w")
s.abort(2)
check_eq((s.get("a"), s.get("b")), ("y", None), "abort restores a and removes b")
check_eq([(r["type"], r.get("k"), r.get("new")) for r in s.buf[-3:]], [("CLR", "b", None), ("CLR", "a", "y"),
                                                                      ("ABORT", None, None)],
         "two CLRs, the last update first, then ABORT")
# 12.4
s.begin(3)
s.update(3, "c", "v")
n = len(d.log)
s.flush_item("c")
check_eq((d.data.get("c"), d.data_lsn["c"]), ("v", s.lsn_of["c"]), "flush_item writes an uncommitted value: steal")
check(d.log[-1]["lsn"] >= d.data_lsn["c"] and len(d.log) > n, "after flushing the log up to its LSN: the WAL rule")
check("c" not in s.dirty(), "c is clean now")
# 12.5
s.update(3, "d", "u")
s.checkpoint()
check_eq((s.dirty(), d.log[-1]["type"], d.log[-1]["active"]), ([], "CHECKPOINT", [3]), "checkpoint: all clean, T3")

# 12.6: one crash by hand
s2, rep = wal.recover(d)
check_eq(rep["losers"], [3], "T3 was active: a loser")
check_eq((s2.get("a"), s2.get("b"), s2.get("c"), s2.get("d")), ("y", None, None, None), "T1 kept, T2 and T3 gone")
check_eq((rep["scanned"], rep["redone"]), (0, 0), "nothing to scan or redo after the checkpoint")
check_eq(rep["undone"], 2, "T3's two updates undone")

# crash after every event
rng = random.Random(402)
ok_state = ok_wal = ok_again = True
crashes = 0
for w in range(60):
    ev = wal.workload(rng, n_txn=rng.randint(3, 10), p_checkpoint=rng.choice([0, 0.05, 0.2]))
    for i in range(len(ev) + 1):
        d = wal.Disk()
        s = wal.Store(d)
        for e in ev[:i]:
            wal.play(s, [e])
            top = d.log[-1]["lsn"] if d.log else 0
            ok_wal &= all(v <= top for v in d.data_lsn.values())
        committed = {e[1] for e in ev[:i] if e[0] == "commit"}
        s2, rep = wal.recover(d)
        crashes += 1
        ok_state &= s2.cache == truth(ev[:i], committed)
        s3, rep3 = wal.recover(d)                     # a crash during or after recovery: recover again
        ok_again &= s3.cache == s2.cache and rep3["losers"] == []
check(ok_wal, "the WAL rule held after every event")
check(ok_state, "%d crashes: recovery always gives exactly the committed values" % crashes)
check(ok_again, "and recovering a second time changes nothing")

# losing the log tail: commit without flush keeps atomicity, not durability
ok, lost = True, 0
for w in range(40):
    ev = wal.workload(rng, n_txn=8)
    d = wal.Disk()
    s = wal.Store(d)
    for e in ev:
        if e[0] == "commit":
            s.commit(e[1], flush=False)
        else:
            wal.play(s, [e])
    acked = {e[1] for e in ev if e[0] == "commit"}
    durable = {r["t"] for r in d.log if r["type"] == "COMMIT"}
    s2, rep = wal.recover(d)
    lost += len(acked - durable)
    ok &= s2.cache == truth(ev, durable)
check(ok, "commit without flush: recovery keeps the commits that reached the disk, and no part of the others")
check(lost > 0, "(and %d acknowledged commits were lost)" % lost)
report("test_wal")
