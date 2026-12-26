"""show_schedules.py (Lab 11): schedules from the lectures classified, a precedence graph drawn, the share of random
schedules that are conflict serialisable, and strict 2PL on random workloads: how often it must abort."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labplot  # noqa: E402
import sched11 as S  # noqa: E402

EXAMPLES = [
    ("serial", "R1(A) W1(A) C1 R2(A) W2(A) C2"),
    ("interleaved, serialisable", "R1(A) W1(A) R2(A) W2(A) R1(B) W1(B) R2(B) W2(B) C1 C2"),
    ("lost update", "R1(A) R2(A) W1(A) W2(A) C1 C2"),
    ("dirty read, commits first", "W1(A) R2(A) C2 C1"),
    ("dirty read, waits for T1", "W1(A) R2(A) C1 C2"),
    ("overwrite before commit", "R1(A) W2(A) W1(A) C1 C2"),
    ("three transactions, a cycle", "R1(A) W2(A) R2(B) W3(B) R3(C) W1(C) C1 C2 C3"),
]
print("%-30s %-14s %-11s %-11s %-6s" % ("schedule", "serial order", "recoverable", "cascadeless", "strict"))
for name, text in EXAMPLES:
    s = S.parse(text)
    c = S.classify(s)
    o = S.serial_order(s)
    print("%-30s %-14s %-11s %-11s %-6s" % (name, "none" if o is None else ", ".join("T%d" % t for t in o),
                                           c["recoverable"], c["cascadeless"], c["strict"]))
    print("    %s" % text)

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch  # noqa: E402
s = S.parse(EXAMPLES[-1][1])
edges = S.precedence(s)
fig, ax = plt.subplots(figsize=(4.2, 3.4))
pos = {t: (math.cos(math.pi / 2 + 2 * math.pi * k / 3), math.sin(math.pi / 2 + 2 * math.pi * k / 3))
       for k, t in enumerate(sorted(S.committed(s)))}
for (a, b) in sorted(edges):
    item = next(s[i][2] for i, j in S.conflicts(s) if s[i][0] == a and s[j][0] == b)
    ax.add_patch(FancyArrowPatch(pos[a], pos[b], arrowstyle="-|>", mutation_scale=16, shrinkA=22, shrinkB=22,
                                 connectionstyle="arc3,rad=0.15", color=labplot.PALETTE[3], lw=1.5))
    mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
    ax.text(mx * 1.8, my * 1.8, item, ha="center", va="center", fontsize=10, color=labplot.PALETTE[3])  # outside the arcs
for t, (x, y) in pos.items():
    ax.add_patch(plt.Circle((x, y), 0.2, color=labplot.PALETTE[0]))
    ax.text(x, y, "T%d" % t, ha="center", va="center", color="white", fontweight="bold")
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-1.2, 1.4)
ax.set_aspect("equal")
ax.axis("off")
ax.set_title("Precedence graph: a cycle, so no serial order", fontsize=10)
print("saved", labplot.save(fig, "lab11_precedence"))


def random_schedule(rng, n_t, n_ops, items):
    progs = {t: [(t, rng.choice("RW"), rng.choice(items)) for _ in range(n_ops)] + [(t, "C", None)]
             for t in range(1, n_t + 1)}
    out = []
    while any(progs.values()):
        t = rng.choice([t for t in progs if progs[t]])
        out.append(progs[t].pop(0))
    return out


rng = random.Random(402)
print()
print("random schedules, 3 operations per transaction: the share that is conflict serialisable")
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
ITEMS = {"2 items": "AB", "4 items": "ABCD", "16 items": "ABCDEFGHIJKLMNOP"}
for k, (label, items) in enumerate(ITEMS.items()):
    shares = []
    for n_t in range(2, 7):
        shares.append(sum(S.serial_order(random_schedule(rng, n_t, 3, items)) is not None for _ in range(500)) / 500)
    print("  %-9s" % label + "  ".join("%d txns %.2f" % (n, v) for n, v in zip(range(2, 7), shares)))
    axes[0].plot(range(2, 7), shares, marker="o", ms=3, label=label, color=labplot.PALETTE[k])
axes[0].set_xlabel("transactions interleaved at random")
axes[0].set_ylabel("share conflict serialisable")
axes[0].set_title("Random interleavings", fontsize=10)
axes[0].legend()
print()
print("strict 2PL on 300 random workloads of 4 transactions, 3 operations each: share of transactions aborted")
names = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef"
counts = [1, 2, 4, 8, 16, 32]
rates = []
for n in counts:
    ab = sum(len(S.strict_2pl(random_schedule(rng, 4, 3, names[:n]))[1]) for _ in range(300))
    rates.append(ab / (300 * 4))
    print("  %2d items: %.3f" % (n, rates[-1]))
axes[1].plot(counts, rates, marker="o", ms=3, color=labplot.PALETTE[3])
axes[1].set_xscale("log", base=2)
axes[1].set_xlabel("items the transactions share")
axes[1].set_ylabel("share of transactions aborted")
axes[1].set_title("Deadlocks under strict 2PL", fontsize=10)
print("saved", labplot.save(fig, "lab11_random"))
