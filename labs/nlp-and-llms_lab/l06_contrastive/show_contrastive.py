"""show_contrastive.py (Lab 6): foodbert trained by contrast on the queries of the training products, against the
untrained encoder and the course's foodbert-sim; what the similarities of a batch look like before and after; and
an inverted file (IVF) that searches a few lists of the collection: recall against speed."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import contrastive as K  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402
import search_given as S  # noqa: E402
import sheets  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
food = nlp.food()
codes = food["code"].tolist()
pos = {c: i for i, c in enumerate(codes)}
rows = food.to_dict("records")
docs = [sheets.sheet(r) for r in rows]
train_q, val_q = nlp.course("queries_train.jsonl"), nlp.course("queries_val.jsonl")
pairs = [(q["query"], docs[pos[q["code"]]]) for q in train_q]
print("%d (query, sheet) pairs from the training products; %d validation queries" % (len(pairs), len(val_q)))


def mrr(model, tok, D=None):
    D = S.encode(model, tok, docs, max_length=256, device=dev) if D is None else D
    Q = S.encode(model, tok, [q["query"] for q in val_q], max_length=32, device=dev)
    ranked = S.dense_top_k(Q, D, 100).tolist()
    return np.mean([S.reciprocal_rank(r, {pos[c] for c in q["relevant"]}) for r, q in zip(ranked, val_q)]), D, Q


# 1. A batch before and after
model, tok = nlp.load_bert("foodbert")
model.to(dev)
batch = pairs[:12]


def sims(m):
    with torch.no_grad():
        q = K.embed(m, tok, [p[0] for p in batch], 32, dev)
        d = K.embed(m, tok, [p[1] for p in batch], 256, dev)
    return (q @ d.T).cpu().numpy()


before = sims(model)
m0, _, _ = mrr(model, tok)
print("\nfoodbert, mean-pooled, not trained to match: MRR %.3f" % m0)
nlp.seed(0)
with nlp.Timer() as t:
    losses = K.train_encoder(model, tok, pairs, steps=200, batch=32, tau=0.05, lr=1e-4, seed=0, device=dev)
print("200 steps of 32 pairs in %.0f s" % t.seconds)
after = sims(model)
m1, D1, Q1 = mrr(model, tok)
sim, stok = nlp.load_bert("foodbert-sim")
m2, D2, Q2 = mrr(sim.to(dev), stok)
print("\nMRR on the validation queries: untrained %.3f; ours after 200 steps %.3f; foodbert-sim (800 steps of 64, "
      "queries drawn afresh each step) %.3f" % (m0, m1, m2))

fig, axs = plt.subplots(1, 3, figsize=(10.0, 3.4), gridspec_kw={"width_ratios": [1, 1, 1.3]})
for ax, M, title in ((axs[0], before, "before: cosines of 12 queries\nand their 12 sheets"),
                     (axs[1], after, "after 200 steps")):
    ax.imshow(M, cmap="viridis", vmin=-0.2, vmax=1)
    ax.set_xlabel("sheet")
    ax.set_ylabel("query")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=9)
    ax.grid(False)
axs[2].plot(range(1, len(losses) + 1), losses, lw=0.8, alpha=0.5)
axs[2].plot(range(25, len(losses) + 1), np.convolve(losses, np.ones(25) / 25, "valid"), lw=2)
axs[2].axhline(np.log(32), ls="--", color="grey", lw=0.8)
axs[2].text(len(losses), np.log(32), "log 32", ha="right", va="bottom", fontsize=8)
axs[2].set_xlabel("step")
axs[2].set_ylabel("InfoNCE loss")
axs[2].set_title("the loss", fontsize=9)
print(labplot.save(fig, "lab06_contrast"))

# 2. The inverted file, on the vectors of foodbert-sim
exact = S.dense_top_k(Q2, D2, 10).tolist()
with nlp.Timer() as t:
    C, _ = K.kmeans(D2, 64, iters=20, seed=0)
ivf = K.IVF(D2, C)
sizes = [len(x) for x in ivf.lists]
print("\nk-means: 64 lists in %.1f s; sizes from %d to %d (mean %.0f)" % (t.seconds, min(sizes), max(sizes),
                                                                        np.mean(sizes)))
rel = [{pos[c] for c in q["relevant"]} for q in val_q]
print("%7s %12s %16s %12s %14s" % ("nprobe", "candidates", "overlap@10", "R@10", "ms per query"))
res = []
for nprobe in (1, 2, 4, 8, 16, 32, 64):
    t0 = time.perf_counter()
    got = K.ivf_search(ivf, Q2, k=10, nprobe=nprobe)
    ms = 1000 * (time.perf_counter() - t0) / len(Q2)
    cand = np.mean([sum(sizes[j] for j in np.argsort(-(q @ C.T), kind="stable")[:nprobe]) for q in Q2])
    ov = K.overlap_at_k(got, exact, 10)
    r10 = np.mean([S.recall_at_k(g, r, 10) for g, r in zip(got, rel)])
    res.append((nprobe, cand, ov, r10, ms))
    print("%7d %12.0f %16.3f %12.3f %14.3f" % res[-1])
fig, ax = plt.subplots(figsize=(5.8, 3.8))
ax.plot([r[1] for r in res], [r[2] for r in res], marker="o", label="overlap with exact search (top 10)")
ax.plot([r[1] for r in res], [r[3] for r in res], marker="s", label="recall at 10 of the relevant sheets")
for r in res:
    ax.annotate("nprobe %d" % r[0], (r[1], r[2]), xytext=(4, -10), textcoords="offset points", fontsize=7)
ax.set_xscale("log")
ax.set_xlabel("sheets scored per query (of %d)" % len(docs))
ax.set_ylabel("share")
ax.set_ylim(0, 1.05)
ax.set_title("An inverted file of 64 lists: fewer sheets, a little less found")
ax.legend(fontsize=8, loc="lower right")
print(labplot.save(fig, "lab06_ivf"))
