"""show_crf.py (Lab 8): names in the English Web Treebank (Universal NER): a BiLSTM tagger with a softmax and with a
CRF, F1 of entities epoch by epoch, the tag pairs each one gets wrong, and the transitions the CRF learnt."""
import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

import crf as R  # noqa: E402
import labplot  # noqa: E402
import nlp  # noqa: E402

labplot.setup()
dev = nlp.device()
print(nlp.show_device(dev))
tr = R.read_iob2(nlp.uner_path("en_ewt-ud-train.iob2.gz"))
dv = R.read_iob2(nlp.uner_path("en_ewt-ud-dev.iob2.gz"))
print("Universal NER, English Web Treebank: %d training sentences, %d development sentences" % (len(tr), len(dv)))
ents = collections.Counter(t for _, tags in tr for t, _, _ in R.spans(tags))
print("entities in training: %s" % ", ".join("%s %d" % x for x in ents.most_common()))
TAGS = ["O", "B-PER", "I-PER", "B-LOC", "I-LOC", "B-ORG", "I-ORG"]
ti = {t: i for i, t in enumerate(TAGS)}
wc = collections.Counter(w.lower() for ws, _ in tr for w in ws)
words = ["<pad>", "<unk>"] + sorted(w for w, n in wc.items() if n >= 2)
wi = {w: i for i, w in enumerate(words)}
shapes = ["<pad>", "<unk>"] + sorted({R.shape(w) for ws, _ in tr for w in ws})
si = {s: i for i, s in enumerate(shapes)}
print("%d words seen twice or more, %d shapes; 'Puttaparthi' has the shape %s" % (len(words) - 2, len(shapes) - 2,
                                                                              R.shape("Puttaparthi")))


def batches(data, size, shuffle, seed=0):
    order = sorted(range(len(data)), key=lambda i: len(data[i][0]))
    groups = [order[i:i + size] for i in range(0, len(order), size)]
    if shuffle:
        np.random.default_rng(seed).shuffle(groups)
    for g in groups:
        T = max(len(data[i][0]) for i in g)
        w = torch.zeros(len(g), T, dtype=torch.long)
        s = torch.zeros(len(g), T, dtype=torch.long)
        y = torch.zeros(len(g), T, dtype=torch.long)
        for b, i in enumerate(g):
            ws, ts = data[i]
            w[b, :len(ws)] = torch.tensor([wi.get(x.lower(), 1) for x in ws])
            s[b, :len(ws)] = torch.tensor([si.get(R.shape(x), 1) for x in ws])
            y[b, :len(ws)] = torch.tensor([ti[t] for t in ts])
        yield g, w.to(dev), s.to(dev), y.to(dev), (w != 0).to(dev) | (torch.arange(T, device=dev) == 0)


def predict(model, data):
    out = [None] * len(data)
    model.eval()
    for g, w, s, _, m in batches(data, 128, False):
        for i, p in zip(g, model.predict(w, s, m)):
            out[i] = [TAGS[k] for k in p]
    model.train()
    return out


def invalid(seqs):
    n = 0
    for tags in seqs:
        for a, b in zip(["O"] + tags, tags):
            if b.startswith("I-") and a[2:] != b[2:]:
                n += 1
    return n


gold = [t for _, t in dv]
hist, models = {}, {}
for use_crf in (False, True):
    name = "BiLSTM + CRF" if use_crf else "BiLSTM + softmax"
    nlp.seed(0)
    model = R.Tagger(len(words), len(shapes), len(TAGS), use_crf).to(dev)
    opt = torch.optim.Adam(model.parameters(), lr=2e-3)
    hist[name] = []
    with nlp.Timer() as t:
        for ep in range(1, 7):
            for _, w, s, y, m in batches(tr, 32, True, seed=ep):
                opt.zero_grad()
                loss = model.loss(w, s, y, m)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
                opt.step()
            hist[name].append(R.span_prf(gold, predict(model, dv))[2])
    models[name] = model
    pred = predict(model, dv)
    p, r, f = R.span_prf(gold, pred)
    print("\n%s (%d parameters), 6 epochs in %.0f s: F1 by epoch %s" % (name, nlp.count_params(model), t.seconds,
                                                                        " ".join("%.3f" % x for x in hist[name])))
    print("    development: precision %.3f, recall %.3f, F1 %.3f; tag pairs that BIO forbids (O then I-X, or "
          "B-X/I-X then I-Y): %d" % (p, r, f, invalid(pred)))
    for typ in ("PER", "LOC", "ORG"):
        keep = lambda tags: [t if t[2:] == typ else "O" for t in tags]          # noqa: E731
        print("    %s: F1 %.3f" % (typ, R.span_prf([keep(g) for g in gold], [keep(q) for q in pred])[2]))

fig, ax = plt.subplots(figsize=(5.6, 3.6))
for name, v in hist.items():
    ax.plot(range(1, len(v) + 1), v, marker="o", label=name)
ax.set_xlabel("epoch")
ax.set_ylabel("entity F1 (development)")
ax.set_title("Named entities: a CRF on top of the BiLSTM")
ax.legend()
print(labplot.save(fig, "lab08_f1"))

crf = models["BiLSTM + CRF"].crf
M = crf.trans.detach().cpu().numpy()
fig, ax = plt.subplots(figsize=(5.4, 4.6))
lim = np.abs(M).max()
im = ax.imshow(M, cmap="RdBu", vmin=-lim, vmax=lim)
for i in range(len(TAGS)):
    for j in range(len(TAGS)):
        ax.text(j, i, "%.1f" % M[i, j], ha="center", va="center", fontsize=7,
                color="white" if abs(M[i, j]) > 0.6 * lim else "black")
ax.set_xticks(range(len(TAGS)))
ax.set_xticklabels(TAGS, rotation=45, ha="right")
ax.set_yticks(range(len(TAGS)))
ax.set_yticklabels(TAGS)
ax.set_xlabel("next tag")
ax.set_ylabel("tag")
ax.grid(False)
ax.set_title("The transition scores the CRF learnt")
fig.colorbar(im, ax=ax, shrink=0.8)
print(labplot.save(fig, "lab08_transitions"))

pred = predict(models["BiLSTM + CRF"], dv)
print("\nthree sentences with a mistake of the CRF tagger:")
shown = 0
for (ws, g), p in zip(dv, pred):
    if R.spans(g) != R.spans(p) and 5 <= len(ws) <= 14 and shown < 3:
        print("    %s\n      true %s\n      got  %s" % (" ".join(ws), sorted(R.spans(g)), sorted(R.spans(p))))
        shown += 1
