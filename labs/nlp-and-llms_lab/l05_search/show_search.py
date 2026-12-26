"""show_search.py (Lab 5): 6,753 product sheets searched with the queries of the validation products: BM25 with
its two settings, dense search with the course's sentence encoder foodbert-sim, and the two fused by reciprocal
rank fusion; where each one fails."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import nlp  # noqa: E402
import search as S  # noqa: E402
import sheets  # noqa: E402

labplot.setup()
dev = nlp.device()
food = nlp.food()
codes = food["code"].tolist()
pos = {c: i for i, c in enumerate(codes)}
docs = [sheets.sheet(r) for r in food.to_dict("records")]
print("%d product sheets; the first:\n%s" % (len(docs), docs[0]))
with nlp.Timer() as t:
    ix = S.Index(docs)
print("\ninverted index: %d terms, average sheet %.0f terms, built in %.1f s" % (len(ix.postings), ix.avgdl,
                                                                               t.seconds))
train_q, val_q = nlp.course("queries_train.jsonl"), nlp.course("queries_val.jsonl")
print("queries: %d to tune on (training products), %d to report on (validation products)" % (len(train_q),
                                                                                             len(val_q)))
for q in val_q[:4]:
    print("    %-34s -> %s" % (q["query"], food["product_name"].iloc[pos[q["code"]]]))


def evaluate(runs, queries):
    out = {"R@1": [], "R@10": [], "MRR": [], "nDCG@10": []}
    for ranked, q in zip(runs, queries):
        rel = {pos[c] for c in q["relevant"]}
        out["R@1"].append(S.recall_at_k(ranked, rel, 1))
        out["R@10"].append(S.recall_at_k(ranked, rel, 10))
        out["MRR"].append(S.reciprocal_rank(ranked[:100], rel))
        out["nDCG@10"].append(S.ndcg_at_k(ranked, rel, 10))
    return {k: float(np.mean(v)) for k, v in out.items()}


def bm25_runs(queries, k1=1.2, b=0.75, k=100):
    return [[d for d, _ in S.top_k(S.bm25(ix, q["query"], k1, b), k)] for q in queries]


# 1. BM25's two settings, tuned on 1,000 training queries
print("\nMRR of BM25 on 1,000 training queries")
tune = train_q[:1000]
grid = {}
for k1 in (0.6, 1.2, 2.0):
    grid[k1] = {b: evaluate(bm25_runs(tune, k1, b), tune)["MRR"] for b in (0.0, 0.25, 0.5, 0.75, 1.0)}
print("%8s %s" % ("k1 \\ b", " ".join("%7.2f" % b for b in (0.0, 0.25, 0.5, 0.75, 1.0))))
for k1, row in grid.items():
    print("%8.1f %s" % (k1, " ".join("%7.4f" % v for v in row.values())))
k1, b = max(((k1, b) for k1 in grid for b in grid[k1]), key=lambda kb: grid[kb[0]][kb[1]])
print("chosen: k1 = %.1f, b = %.2f" % (k1, b))

# 2. Dense search
model, tok = nlp.load_bert("foodbert-sim")
model.to(dev)
with nlp.Timer() as t:
    D = S.encode(model, tok, docs, batch=64, max_length=256, device=dev)
print("\n%d sheets encoded by foodbert-sim (%d parameters) in %.0f s on %s" % (len(docs), nlp.count_params(model),
                                                                            t.seconds, dev))
Q = S.encode(model, tok, [q["query"] for q in val_q], max_length=32, device=dev)
with nlp.Timer() as t:
    dense = S.dense_top_k(Q, D, 100).tolist()
print("dense search of %d queries in %.2f s" % (len(val_q), t.seconds))
bm = bm25_runs(val_q, k1, b)
fused = [S.rrf([x, y], k=60) for x, y in zip(bm, dense)]
base, _ = nlp.load_bert("foodbert")
D0 = S.encode(base.to(dev), tok, docs, max_length=256, device=dev)
Q0 = S.encode(base, tok, [q["query"] for q in val_q], max_length=32, device=dev)
plain = S.dense_top_k(Q0, D0, 100).tolist()

runs = {"BM25": bm, "foodbert, not trained to match": plain, "foodbert-sim (dense)": dense,
        "BM25 + dense (RRF)": fused}
print("\n%-32s %7s %7s %7s %8s" % ("on %d validation queries" % len(val_q), "R@1", "R@10", "MRR", "nDCG@10"))
for name, r in runs.items():
    m = evaluate(r, val_q)
    print("%-32s %7.3f %7.3f %7.3f %8.3f" % (name, m["R@1"], m["R@10"], m["MRR"], m["nDCG@10"]))


# 3. Queries with a word that is not on the sheet (often a slip of typing)
def off_sheet(q):
    return any(t not in set(S.analyse(docs[pos[q["code"]]])) for t in S.analyse(q["query"]))


kinds = [off_sheet(q) for q in val_q]
print("\n%d queries have a word that is not on their product's sheet; %d have every word on it" % (
    sum(kinds), len(kinds) - sum(kinds)))
print("%-32s %14s %14s" % ("MRR", "every word on", "a word off"))
for name, r in runs.items():
    on = evaluate([x for x, k in zip(r, kinds) if not k], [q for q, k in zip(val_q, kinds) if not k])["MRR"]
    off = evaluate([x for x, k in zip(r, kinds) if k], [q for q, k in zip(val_q, kinds) if k])["MRR"]
    print("%-32s %14.3f %14.3f" % (name, on, off))

shown = 0
print("\nfound first by dense search, missed by BM25 in its top 10:")
for q, x, y in zip(val_q, bm, dense):
    rel = {pos[c] for c in q["relevant"]}
    if y[0] in rel and not rel & set(x[:10]) and shown < 4:
        print("    %-30s -> %s" % (q["query"], food["product_name"].iloc[y[0]]))
        shown += 1
shown = 0
print("found first by BM25, missed by dense search in its top 10:")
for q, x, y in zip(val_q, bm, dense):
    rel = {pos[c] for c in q["relevant"]}
    if x and x[0] in rel and not rel & set(y[:10]) and shown < 4:
        print("    %-30s -> %s" % (q["query"], food["product_name"].iloc[x[0]]))
        shown += 1

# 4. Recall at k
ks = list(range(1, 51))
fig, ax = plt.subplots(figsize=(6.2, 3.9))
for (name, r), c in zip(runs.items(), labplot.PALETTE):
    rec = [np.mean([S.recall_at_k(x, {pos[cd] for cd in q["relevant"]}, k) for x, q in zip(r, val_q)]) for k in ks]
    ax.plot(ks, rec, color=c, label=name)
ax.set_xlabel("k (results read)")
ax.set_ylabel("recall at k")
ax.set_ylim(0, 1)
ax.set_title("Two kinds of search, and the two fused")
ax.legend(fontsize=8, loc="lower right")
print(labplot.save(fig, "lab05_recall"))
