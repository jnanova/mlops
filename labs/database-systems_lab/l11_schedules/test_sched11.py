"""Tests of Lab 11: sched11.py, on schedules from the lectures and on random ones checked by brute force.
Run: make test."""
import itertools
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import sched11 as S  # noqa: E402

P = S.parse


def conflict_pairs(s):                       # the order of every conflicting pair, as transactions and items
    c = {t for t, a, x in s if a == "C"}
    ops = [(k, o) for k, o in enumerate(s) if o[1] in "RW" and o[0] in c]
    return {(o1, o2) for (k1, o1), (k2, o2) in itertools.combinations(ops, 2)
            if o1[0] != o2[0] and o1[2] == o2[2] and "W" in (o1[1], o2[1])}


def brute_serialisable(s):
    c = sorted({t for t, a, x in s if a == "C"})
    mine = conflict_pairs(s)
    for order in itertools.permutations(c):
        serial = [o for t in order for o in s if o[0] == t]
        if conflict_pairs(serial) == mine:
            return True
    return False


def random_schedule(rng, n_t=3, n_ops=3, items="ABC", abort=0.0):
    progs = {t: [(t, rng.choice("RW"), rng.choice(items)) for _ in range(n_ops)] + [(t, "A" if rng.random() < abort
                                                                                       else "C", None)]
             for t in range(1, n_t + 1)}
    s = []
    while any(progs.values()):
        t = rng.choice([t for t in progs if progs[t]])
        s.append(progs[t].pop(0))
    return s


s1 = P("R1(A) W1(A) R2(A) W2(A) R1(B) W1(B) R2(B) W2(B) C1 C2")
s2 = P("R1(A) R2(A) W1(A) W2(A) C1 C2")
# 11.1
check_eq(S.conflicts(P("R1(A) R2(A) W2(A) C1 C2")), [(0, 2)], "R1(A) then W2(A): one conflict; R1 R2 is none")
check_eq(S.conflicts(s2), [(0, 3), (1, 2), (2, 3)], "the lost update: three conflicts")
check_eq(S.conflicts(P("W1(A) W2(A) C2 A1")), [], "an aborted transaction's operations are left out")
# 11.2
check_eq(S.precedence(s1), {(1, 2)}, "T1 -> T2")
check_eq(S.precedence(s2), {(1, 2), (2, 1)}, "a cycle: T1 -> T2 -> T1")
# 11.3
check_eq(S.serial_order(s1), [1, 2], "serialisable as T1, T2")
check_eq(S.serial_order(s2), None, "the lost update is not serialisable")
check_eq(S.serial_order(P("R3(A) W1(B) R2(B) W2(C) R3(C) C1 C2 C3")), [1, 2, 3], "T1, T2, T3")
check_eq(S.serial_order(P("R2(A) W1(A) C1 C2")), [2, 1], "T2 before T1")
rng = random.Random(402)
ok, n_yes = True, 0
for _ in range(400):
    s = random_schedule(rng, rng.randint(2, 4), rng.randint(1, 3))
    o = S.serial_order(s)
    b = brute_serialisable(s)
    n_yes += b
    ok &= (o is not None) == b
    if o is not None:
        ok &= conflict_pairs([op for t in o for op in s if op[0] == t]) == conflict_pairs(s)
check(ok, "400 random schedules: the same answer as trying every serial order (%d serialisable)" % n_yes)

# 11.4, 11.5
s = P("W1(A) R2(A) W1(B) C1 R2(B) C2")
check_eq(S.reads_from(s), [(1, 2, 1, "A"), (4, 2, 1, "B")], "T2 reads A and B from T1")
check_eq(S.reads_from(P("W1(A) A1 R2(A) C2")), [], "nothing is read from an aborted transaction")
check_eq(S.reads_from(P("W2(A) R2(A) C2")), [], "nor from oneself")
check_eq(S.classify(s), {"recoverable": True, "cascadeless": False, "strict": False}, "recoverable only")
check_eq(S.classify(P("W1(A) R2(A) C2 C1")), {"recoverable": False, "cascadeless": False, "strict": False},
         "T2 commits before T1: not recoverable")
check_eq(S.classify(P("W1(A) C1 R2(A) W2(A) C2")), {"recoverable": True, "cascadeless": True, "strict": True},
         "every read and write after the commit: strict")
check_eq(S.classify(P("R1(A) W2(A) W1(A) C1 C2")), {"recoverable": True, "cascadeless": True, "strict": False},
         "T1 overwrites T2's uncommitted write: cascadeless, not strict")
check_eq(S.classify(P("W1(A) R2(A) A1 A2")), {"recoverable": True, "cascadeless": False, "strict": False},
         "T2 read dirty data but did not commit: still recoverable")
ok = True
for _ in range(300):
    c = S.classify(random_schedule(rng, 3, 2, "AB", 0.2))
    ok &= (not c["strict"] or c["cascadeless"]) and (not c["cascadeless"] or c["recoverable"])
check(ok, "on 300 random schedules: strict => cascadeless => recoverable")

# 11.6
L = {}
check_eq([S.grant(L, 1, "S", "A"), S.grant(L, 2, "S", "A"), S.grant(L, 1, "X", "A")], [True, True, False],
         "S + S shared; no upgrade while T2 also reads")
check_eq(L, {"A": ("S", {1, 2})}, "a refused request changes nothing")
L = {}
check_eq([S.grant(L, 1, "S", "B"), S.grant(L, 1, "X", "B"), S.grant(L, 2, "S", "B"), S.grant(L, 1, "S", "B")],
         [True, True, False, True], "T1 alone upgrades to X; T2 must wait; T1 keeps X")
check_eq(L, {"B": ("X", {1})}, "the table")

# 11.7
check_eq(S.find_cycle({1: {2}, 2: {3}, 3: set()}), None, "a chain is no deadlock")
check_eq(S.find_cycle({1: {2}, 2: {3}, 3: {1}}), [1, 2, 3], "1 -> 2 -> 3 -> 1")
check_eq(S.find_cycle({4: {5}, 5: {4}, 1: {4}}), [4, 5], "1 waits for a deadlock it is not part of")
check_eq(S.find_cycle({}), None, "no waits")

# strict 2PL, using both
out, ab, log = S.strict_2pl(P("R1(A) R2(B) W1(B) W2(A) C1 C2"))
check_eq((ab, log), ([2], ["deadlock T1 -> T2 -> T1: T2 aborted"]), "the classic deadlock: T2, the younger, aborts")
check_eq(S.fmt(out), "R1(A) R2(B) A2 W1(B) C1", "and T1 goes on")
ok = True
for _ in range(200):
    req = random_schedule(rng, rng.randint(2, 4), rng.randint(1, 3), "ABC")
    out, ab, log = S.strict_2pl(req)
    ok &= brute_serialisable(out) and S.classify(out)["strict"]
    ok &= all((t, a, x) in out for t, a, x in req if t not in ab)
check(ok, "200 random workloads under strict 2PL: always conflict serialisable and strict")
report("test_sched11")
