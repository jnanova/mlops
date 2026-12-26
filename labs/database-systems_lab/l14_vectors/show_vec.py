"""show_vec.py (Lab 14): the nearest neighbours of three products, a map of the embeddings, an IVF index by hand,
pgvector's HNSW and IVFFlat indexes measured (recall against time), and what a filter does to an approximate
search."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import numpy as np  # noqa: E402
import vec  # noqa: E402

conn = labdb.connect()
codes, E, groups = vec.setup(conn)
pos = {c: i for i, c in enumerate(codes)}
names = dict(labdb.rows(conn, "SELECT code, product_name FROM food.product"))
conn.rollback()
print("l14.item: %d products, vectors of %d numbers" % E.shape)
for word in ("marie", "paneer", "masala oats"):
    c = next(c for c in codes if word in (names[c] or "").lower())
    near = vec.knn_sql(conn, c, 5)
    print("nearest to %r: %s" % (names[c], "; ".join(names[n] for n in near)))

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
U, S, Vt = np.linalg.svd(E - E.mean(axis=0), full_matrices=False)
P = U[:, :2] * S[:2]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
top = [g for g, _ in sorted(((g, sum(x == g for x in groups)) for g in set(groups) if g), key=lambda t: -t[1])[:6]]
for g in top:
    m = np.array([x == g for x in groups])
    axes[0].scatter(P[m, 0], P[m, 1], s=3, alpha=0.5, label=g, color=labplot.GROUP_COLOURS.get(g))
axes[0].set_title("The embeddings: two principal directions", fontsize=10)
axes[0].legend(fontsize=7, markerscale=3, loc="best")
axes[0].set_xticks([])
axes[0].set_yticks([])

# IVF by hand
rng = np.random.default_rng(402)
Q = rng.choice(len(E), 200, replace=False)
truth = {int(i): [int(j) for j in vec.knn(E, E[i], 11) if j != i][:10] for i in Q}
idx = vec.ivf_build(E, 64)
print()
print("IVF by hand, 64 lists: recall@10 over 200 queries, and the share of the rows compared")
hand = []
for nprobe in (1, 2, 4, 8, 16, 32, 64):
    r, comp = [], []
    for i in Q:
        got, n = vec.ivf_search(idx, E, E[i], 11, nprobe)
        r.append(vec.recall([int(g) for g in got if g != i][:10], truth[int(i)]))
        comp.append(n / len(E))
    hand.append((np.mean(comp), np.mean(r)))
    print("  nprobe %2d: recall %.3f, compared %.1f%%" % (nprobe, np.mean(r), 100 * np.mean(comp)))

# pgvector
print()
t0 = time.perf_counter()
labdb.script(conn, "indexes.sql")
print("building both indexes: %.1f s" % (time.perf_counter() - t0))
kth = {int(i): float(E[truth[int(i)][-1]] @ E[i]) for i in Q}


def recall_ties(got, i):
    """The share of the 10 returned (the query itself left out) that are as near as the 10th true neighbour: rows
    with equal vectors (the same product entered twice) can then take each other's places."""
    got = [g for g in got if g != codes[i]][:10]
    return sum(float(E[pos[g]] @ E[i]) >= kth[i] - 1e-6 for g in got) / 10


def measure(settings, drop):
    rs, ts = [], []
    for i in Q:
        with conn.cursor() as cur:
            cur.execute("DROP INDEX l14.%s" % drop)
            for s in settings:
                cur.execute("SET LOCAL " + s)
            v = "[" + ",".join("%.6g" % x for x in E[i]) + "]"
            t0 = time.perf_counter()
            cur.execute("SELECT code FROM l14.item ORDER BY emb <=> %s::vector LIMIT 11", (v,))
            got = [r[0] for r in cur.fetchall()]
            ts.append((time.perf_counter() - t0) * 1000)
        conn.rollback()
        rs.append(recall_ties(got, int(i)))
    return np.mean(rs), np.median(ts)


r, t = measure(("enable_indexscan = off",), "item_ivf")
print("exact (no index): recall %.3f, %.2f ms a query (median)" % (r, t))
exact_ms = t
hn, iv = [], []
for ef in (10, 20, 40, 80, 160):
    r, t = measure(("hnsw.ef_search = %d" % ef,), "item_ivf")
    hn.append((t, r))
    print("HNSW, ef_search %3d: recall %.3f, %.2f ms" % (ef, r, t))
for p in (1, 2, 4, 8, 16, 64):
    r, t = measure(("ivfflat.probes = %d" % p,), "item_hnsw")
    iv.append((t, r))
    print("IVFFlat, probes %2d: recall %.3f, %.2f ms" % (p, r, t))
axes[1].plot([t for t, _ in hn], [r for _, r in hn], marker="o", ms=3, label="HNSW (ef_search 10 to 160)",
             color=labplot.PALETTE[0])
axes[1].plot([t for t, _ in iv], [r for _, r in iv], marker="s", ms=3, ls="--",
             label="IVFFlat (probes 1 to 64)", color=labplot.PALETTE[1])
axes[1].axvline(exact_ms, color="grey", lw=0.8)
axes[1].text(exact_ms, 0.5, " exact search\n (no index)", color="grey", fontsize=8,
             transform=axes[1].get_xaxis_transform())
axes[1].set_xlabel("milliseconds a query (median)")
axes[1].set_ylabel("recall@10 (ties counted)")
axes[1].set_title("pgvector: recall against time", fontsize=10)
axes[1].legend(fontsize=8, loc="lower right")
print("saved", labplot.save(fig, "lab14_vectors"))

# a filter after an approximate search
print()
small = [g for g, n in sorted(((g, sum(x == g for x in groups)) for g in set(groups) if g), key=lambda t: t[1])
         if n >= 20][0]
qi = [int(i) for i in Q if groups[i] != small][:50]
print("the 10 nearest products in the group %r (%d products), for 50 products of other groups:"
      % (small, sum(x == small for x in groups)))
for label, sets in (("exact", ("enable_indexscan = off",)),
                    ("the planner's choice", ("hnsw.ef_search = 40",)),
                    ("HNSW, ef_search 40", ("hnsw.ef_search = 40", "enable_seqscan = off")),
                    ("HNSW, iterative scan", ("hnsw.ef_search = 40", "enable_seqscan = off",
                                              "hnsw.iterative_scan = strict_order"))):
    lens = []
    for i in qi:
        conn.execute("DROP INDEX l14.item_ivf")           # inside the transaction that ann_sql rolls back
        got = vec.ann_sql(conn, E[i], 10, sets, "food_group = '%s'" % small.replace("'", "''"))
        lens.append(len(got))
    print("  %-20s returned %.1f rows on average (min %d)" % (label, np.mean(lens), min(lens)))
