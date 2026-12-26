"""show_wal.py (Lab 12): a crash and its recovery step by step; how much recovery redoes, with and without
checkpoints; what fsync costs and what group commit saves; and the WAL of PostgreSQL measured."""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import wal  # noqa: E402


def rec(r):
    x = "%3d %-10s" % (r["lsn"], r["type"])
    if r["t"] is not None:
        x += " T%d" % r["t"]
    if "k" in r:
        x += " %s: %s -> %s" % (r["k"], r["old"], r["new"])
    if "active" in r:
        x += " active %s" % r["active"]
    return x


d = wal.Disk()
s = wal.Store(d)
s.begin(1)
s.update(1, "a", "a1")
s.begin(2)
s.update(2, "b", "b2")
s.commit(1)
s.update(2, "c", "c2")
s.flush_item("b")                         # steal: T2's uncommitted b reaches the disk
s.begin(3)
s.update(3, "a", "a3")
s.commit(3, flush=False)                  # acknowledged, but its COMMIT record is still in memory
print("the log on disk at the crash:")
for r in d.log:
    print("   " + rec(r))
print("still in memory (lost): " + "; ".join(rec(r).strip() for r in s.buf))
print("values on disk: %s" % d.data)
n_before = len(d.log)
s2, rep = wal.recover(d)
print("recovery: redone %d, undone %d, losers %s" % (rep["redone"], rep["undone"], rep["losers"]))
print("values after recovery: %s (T1 kept; T2 undone, b restored; T3's commit was never on disk)"
      % dict(sorted(s2.cache.items())))
print("records written by recovery: " + "; ".join(rec(r).strip() for r in d.log[n_before:]))

# how much is redone, by the position of the crash
rng = random.Random(402)
ev_plain = wal.workload(rng, n_txn=60, p_checkpoint=0.0)
labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
print()
for k, (name, p_cp) in enumerate((("no checkpoints", 0.0), ("checkpoints (5% of steps)", 0.05))):
    ev = wal.workload(random.Random(402), n_txn=60, p_checkpoint=p_cp)
    xs, redo, scan = [], [], []
    for i in range(0, len(ev) + 1, 2):
        dd = wal.Disk()
        ss = wal.Store(dd)
        wal.play(ss, ev[:i])
        n_log = len(dd.log)
        _, r = wal.recover(dd)
        xs.append(n_log)
        redo.append(r["redone"])
        scan.append(r["scanned"])
    print("%-28s log of %3d records at the end: the last crash scans %d and redoes %d" % (name, xs[-1], scan[-1],
                                                                                       redo[-1]))
    axes[0].plot(xs, scan, color=labplot.PALETTE[k], label=name, lw=1)
axes[0].set_xlabel("records in the log at the crash")
axes[0].set_ylabel("records read by redo")
axes[0].set_title("Checkpoints bound the work of redo", fontsize=10)
axes[0].legend()

# fsync
print()
os.makedirs("out", exist_ok=True)
path = os.path.join("out", "fsync_test.log")
N = 400
res = []
for group in (1, 10, 100):
    with open(path, "wb") as f:
        t0 = time.perf_counter()
        for i in range(N):
            f.write((json.dumps({"lsn": i, "type": "COMMIT", "t": i}) + "\n").encode())
            if (i + 1) % group == 0:
                f.flush()
                os.fsync(f.fileno())
        f.flush()
        os.fsync(f.fileno())
        dt = time.perf_counter() - t0
    res.append((group, N / dt))
    print("fsync after every %3d commits: %8.0f commits per second" % (group, N / dt))
os.remove(path)
axes[1].bar([str(g) for g, _ in res], [v for _, v in res], color=labplot.PALETTE[0])
axes[1].set_xlabel("commits written per fsync (group commit)")
axes[1].set_ylabel("commits per second")
axes[1].set_title("The cost of making a commit durable", fontsize=10)
axes[1].grid(axis="x", visible=False)
print("saved", labplot.save(fig, "lab12_recovery"))

# PostgreSQL's WAL
print()
conn = labdb.connect()
conn.autocommit = True


def lsn():
    return labdb.scalar(conn, "SELECT pg_current_wal_lsn()")


def wal_bytes(a, b):
    return int(labdb.scalar(conn, "SELECT pg_wal_lsn_diff(%s, %s)", (b, a)))


conn.execute("CREATE SCHEMA IF NOT EXISTS l12")
conn.execute("DROP TABLE IF EXISTS l12.t")
conn.execute("CREATE TABLE l12.t (id int PRIMARY KEY, units int)")
a = lsn()
conn.execute("INSERT INTO l12.t SELECT g, 10 FROM generate_series(1, 10000) g")
b = lsn()
size = labdb.scalar(conn, "SELECT pg_total_relation_size('l12.t')")
print("INSERT of 10000 rows: %d bytes of WAL; the table and its index: %d bytes" % (wal_bytes(a, b), size))
conn.execute("CHECKPOINT")
a = lsn()
conn.execute("UPDATE l12.t SET units = 9 WHERE id = 1")
b = lsn()
conn.execute("UPDATE l12.t SET units = 8 WHERE id = 2")
c = lsn()
print("after a CHECKPOINT, the first UPDATE of one row: %d bytes of WAL (each page changed for the first time"
      " since the checkpoint goes into the log whole); the next, on the same page: %d bytes"
      % (wal_bytes(a, b), wal_bytes(b, c)))
for sc in ("on", "off"):
    conn.execute("SET synchronous_commit = " + sc)
    t0 = time.perf_counter()
    for i in range(1, 1001):
        conn.execute("UPDATE l12.t SET units = units + 1 WHERE id = %s", (i,))     # autocommit: one commit each
    dt = time.perf_counter() - t0
    print("1000 one-row transactions with synchronous_commit = %-3s: %.2f s, %.0f commits per second"
          % (sc, dt, 1000 / dt))
conn.execute("RESET synchronous_commit")
