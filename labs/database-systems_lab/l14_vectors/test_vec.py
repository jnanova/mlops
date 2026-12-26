"""Tests of Lab 14: vec.py and indexes.sql. Run: make test."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
import labdb  # noqa: E402
import numpy as np  # noqa: E402
import vec  # noqa: E402

# 14.1
rng = np.random.default_rng(402)
X = rng.normal(size=(500, 8))
X /= np.linalg.norm(X, axis=1, keepdims=True)
q = X[7]
want = sorted(range(500), key=lambda i: (-float(X[i] @ q), i))[:10]
check_eq(list(vec.knn(X, q, 10)), want, "knn: the 10 most similar rows, most similar first")
check_eq(int(vec.knn(X, q, 1)[0]), 7, "a row is its own nearest neighbour")
T = np.repeat(X[:3], 4, axis=0)
check_eq(list(vec.knn(T, X[1], 4)), [4, 5, 6, 7], "equal similarities in order of index")

conn = labdb.connect()
codes, E, groups = vec.setup(conn)
pos = {c: i for i, c in enumerate(codes)}
check_eq(E.shape[1], 64, "the embeddings: 64 numbers")
check(np.allclose(np.linalg.norm(E, axis=1)[np.linalg.norm(E, axis=1) > 0], 1, atol=1e-4), "of length 1")
# 14.2
qs = [codes[i] for i in np.random.default_rng(1).choice(len(codes), 30, replace=False)]
same, rec = 0, []
for c in qs:
    got = vec.knn_sql(conn, c, 10)
    ex = [codes[i] for i in vec.knn(E, E[pos[c]], 11) if codes[i] != c][:10]
    same += got == ex
    rec.append(len(set(got) & set(ex)) / 10)
check(same >= 27 and np.mean(rec) >= 0.99, "knn_sql agrees with NumPy (%d of 30 lists identical, recall %.3f; float "
                                           "rounding can swap near ties)" % (same, np.mean(rec)))
check_eq(len(vec.knn_sql(conn, codes[0], 5)), 5, "k rows")
check(codes[0] not in vec.knn_sql(conn, codes[0], 5), "the product itself is left out")

# 14.3, 14.4
idx = vec.ivf_build(E, 32)
check_eq(len(idx["lists"]), 32, "32 lists")
allrows = np.concatenate(idx["lists"])
check_eq(sorted(allrows.tolist()), list(range(len(E))), "every row in exactly one list")
check(all((np.diff(l) > 0).all() for l in idx["lists"] if len(l) > 1), "each list in increasing order")
a = np.argmax(E @ idx["centroids"].T, axis=1)
check(all((a[l] == j).all() for j, l in enumerate(idx["lists"])), "each row in the list of its nearest centroid")
qv = E[pos[qs[0]]]
got, n = vec.ivf_search(idx, E, qv, 10, 32)
check_eq((list(got), n), (list(vec.knn(E, qv, 10)), len(E)), "every list probed: the exact answer, all rows compared")
got, n = vec.ivf_search(idx, E, qv, 10, 1)
best = int(np.argmax(idx["centroids"] @ qv))
check_eq(n, len(idx["lists"][best]), "one list probed: only its rows compared")
check(set(got.tolist()) <= set(idx["lists"][best].tolist()), "and the answer comes from it")
# 14.5
check_eq((vec.recall([1, 2, 3], [3, 2, 9, 8]), vec.recall([], [1]), vec.recall([5], [5])), (0.5, 0.0, 1.0), "recall")

# 14.6
labdb.script_until_todo(conn, "indexes.sql")
labdb.done("indexes.sql", "14.6")
d = dict(labdb.rows(conn, "SELECT indexname, indexdef FROM pg_indexes WHERE schemaname = 'l14'"))
conn.rollback()
check("hnsw (emb vector_cosine_ops) WITH (m='16', ef_construction='64')" in d.get("item_hnsw", ""), "item_hnsw")
check("ivfflat (emb vector_cosine_ops) WITH (lists='64')" in d.get("item_ivf", ""), "item_ivf")
with conn.cursor() as cur:
    cur.execute("EXPLAIN SELECT code FROM l14.item ORDER BY emb <=> %s::vector LIMIT 10",
                ("[" + ",".join(["0.125"] * 64) + "]",))
    plan = " ".join(r[0] for r in cur.fetchall())
conn.rollback()
check("Index Scan using item_" in plan, "a query by a constant vector uses an approximate index")

# 14.7
ok, rec = 0, []
for c in qs:
    got = vec.filtered_sql(conn, c, 10)
    g = groups[pos[c]]
    if g is None:
        ok += got == []
        rec.append(1.0)
        continue
    cand = np.array([i for i in range(len(codes)) if groups[i] == g and codes[i] != c])
    ex = [codes[cand[i]] for i in vec.knn(E[cand], E[pos[c]], 10)]
    ok += got == ex
    rec.append(len(set(got) & set(ex)) / max(1, len(ex)))
check(ok >= 27 and np.mean(rec) >= 0.99, "filtered_sql: the nearest in the same group (%d of 30 identical)" % ok)
report("test_vec")
