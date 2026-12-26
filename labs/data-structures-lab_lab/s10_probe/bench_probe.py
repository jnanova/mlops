"""bench_probe.py: the measurements of bench_probe.c with probe.py (the same probe counts), and our table against
dict (Session 10)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from probe import ProbeTab, pt_add, pt_find, pt_delete, pt_rehash  # noqa: E402

M = 65536


def fail_cost(t):
    t.probes = 0
    for i in range(20000):
        pt_find(t, "miss%d" % i)
    return t.probes / 20000


print("probes per search in a table of %d slots, measured and predicted" % M)
print("%5s %7s %15s %10s %18s" % ("load", "found", "1/2(1+1/(1-a))", "not found", "1/2(1+1/(1-a)^2)"))
t, n = ProbeTab(M, 0), 0
# TODO 10.10: Add keys key<n> until n reaches a * M; measure both searches; print them beside the formulas

print()
print("tombstones: each step deletes one key and adds a new one")
print("%8s %8s %10s %10s" % ("steps", "used/m", "found", "not found"))
t = ProbeTab(M, 0)
for n in range(M // 2):
    pt_add(t, "key%d" % n)
lo, n = 0, M // 2
for step in range(40001):
    if step % 10000 == 0:
        t.probes = 0
        for i in range(lo, n):
            pt_find(t, "key%d" % i)
        succ = t.probes / (n - lo)
        print("%8d %8.2f %10.2f %10.2f" % (step, t.used / M, succ, fail_cost(t)))
    pt_delete(t, "key%d" % lo)
    lo += 1
    pt_add(t, "key%d" % n)
    n += 1
pt_rehash(t)
print("after pt_rehash: used/m %.2f, not found %.2f probes" % (t.used / M, fail_cost(t)))


def fill_ours(keys):
    t = ProbeTab(8, 0.5)
    for k in keys:
        pt_add(t, k)


def fill_dict(keys):
    d = {}
    for k in keys:
        d[k] = d.get(k, 0) + 1


print()
print("%9s %13s %13s" % ("keys", "ours add ns", "dict add ns"))
for N in (10000, 100000):
    keys = ["key%d" % i for i in range(N)]
    print("%9d %13.0f %13.0f" % (N, 1e9 * best_of(3, fill_ours, keys) / N, 1e9 * best_of(3, fill_dict, keys) / N))
