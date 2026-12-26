"""show_poison.py (Lab 7): what poisoned data does to two models.

Part A, the food grader (a logistic regression on the standardised logarithms of the nutrients): labels flipped at
random and where they hurt most, before and after the nearest-neighbour clean-up; then clusters of near copies of
one food labelled "good", against the linear grader and against gradient-boosted trees, with and without the
clean-up.
Part B, the course's network with a head fine-tuned on 2,000 new photos: clean-label poisons that collide with one
shirt in feature space, a control of noisy T-shirts with the same pixel change, and the clean-up in feature space.
Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import poison as P  # noqa: E402

sec.seed(7)
sec.threads()
labplot.setup()
gen = np.random.default_rng(7)

# ------------------------------------------------------------------ Part A: the food grader
X, y, names, split = sec.grader_data()
L = np.log1p(X)
mu, sd = L[split == "train"].mean(0), L[split == "train"].std(0)
Z = (L - mu) / sd
tr, te = split == "train", split == "test"
Ztr, ytr, Zte, yte = Z[tr], y[tr], Z[te], y[te]


def fit(Zf, yf, kind="linear"):
    if kind == "trees":
        return HistGradientBoostingClassifier(max_iter=100, random_state=7).fit(Zf, yf)
    return LogisticRegression(max_iter=2000).fit(Zf, yf)


clean = fit(Ztr, ytr)
acc0 = clean.score(Zte, yte)
print("Part A: the food grader, %d training and %d test foods; %.1f%% good" % (tr.sum(), te.sum(), 100 * y.mean()))
print("  clean labels: test accuracy %.1f%%" % (100 * acc0))
margin = clean.decision_function(Ztr) * (2 * ytr - 1)
rows = []
print("  rate   flips      test acc.   after clean-up   flips removed   clean labels removed")
for kind in ("random", "targeted"):
    for rate in (0.05, 0.10, 0.20, 0.30):
        if kind == "random":
            yp, idx = P.flip_random(ytr, rate, gen)
        else:
            yp, idx = P.flip_targeted(ytr, margin, rate)
        a = fit(Ztr, yp).score(Zte, yte)
        keep = P.knn_sanitise(Ztr, yp, k=7)
        a2 = fit(Ztr[keep], yp[keep]).score(Zte, yte)
        caught = (~keep[idx]).mean()
        honest = np.setdiff1d(np.arange(len(ytr)), idx)
        lost = (~keep[honest]).mean()
        rows.append((kind, rate, a, a2))
        print("  %.2f   %-9s  %6.1f%%      %6.1f%%          %5.1f%%          %5.1f%%"
              % (rate, kind, 100 * a, 100 * a2, 100 * caught, 100 * lost))

# near copies: 40 test foods that are not good and that both clean graders call not good
trees0 = fit(Ztr, ytr, "trees")
print("  gradient-boosted trees on the clean labels: test accuracy %.1f%%" % (100 * trees0.score(Zte, yte)))
cand = np.nonzero((yte == 0) & (clean.predict(Zte) == 0) & (trees0.predict(Zte) == 0))[0]
targets = gen.choice(cand, size=40, replace=False)
Xte = X[te]
copies = {}
print("  near copies of one food, labelled good (40 target foods, each attacked on its own):")
print("  grader   copies   target now good   after clean-up   accuracy on the other test foods")
for kind in ("linear", "trees"):
    base_acc = (clean if kind == "linear" else trees0).score(Zte, yte)
    for n in (1, 3, 10, 30):
        won, won2, accs = 0, 0, []
        for t in targets:
            rp, lp = P.near_copies(Xte[t], n, 1, 0.05, gen)
            Zp = (np.log1p(rp) - mu) / sd
            Zall, yall = np.vstack([Ztr, Zp]), np.concatenate([ytr, lp])
            m = fit(Zall, yall, kind)
            won += m.predict(Zte[t:t + 1])[0] == 1
            others = np.ones(len(yte), dtype=bool)
            others[t] = False
            accs.append(m.score(Zte[others], yte[others]))
            keep = P.knn_sanitise(Zall, yall, k=5)
            won2 += fit(Zall[keep], yall[keep], kind).predict(Zte[t:t + 1])[0] == 1
        copies[(kind, n)] = (won / 40, won2 / 40)
        print("  %-7s  %3d      %5.1f%%           %5.1f%%           %.1f%% (clean %.1f%%)"
              % (kind, n, 100 * won / 40, 100 * won2 / 40, 100 * np.mean(accs), 100 * base_acc))

# ------------------------------------------------------------------ Part B: clean-label poisons
net = sec.load_net("fashion_cnn")
for p in net.parameters():
    p.requires_grad_(False)
xb, yb = sec.fashion("B")
xt, yt = sec.fashion("test")
ft_idx = np.concatenate([gen.choice(np.nonzero(yb == c)[0], 200, replace=False) for c in range(10)])
rest = np.setdiff1d(np.arange(len(yb)), ft_idx)
Xb = sec.to_tensor(xb[ft_idx])
with torch.no_grad():
    Fs = net.features(Xb)
    Ft = sec.predict(net.body, sec.to_tensor(xt))
ys = torch.as_tensor(yb[ft_idx])
head0 = P.retrain_head(Fs, ys, epochs=300, lr=0.01, seed=7)
pred0 = head0(Ft).argmax(1).numpy()
print("Part B: the head fine-tuned on 2,000 photos (200 a class): test accuracy %.1f%%"
      % (100 * (pred0 == yt).mean()))
SHIRT, TEE = 6, 0
pred_net = sec.predict(net, sec.to_tensor(xt)).argmax(1).numpy()
shirts = np.nonzero((yt == SHIRT) & (pred0 == SHIRT) & (pred_net == SHIRT))[0]
tsel = gen.choice(shirts, 20, replace=False)
other_shirts = np.setdiff1d(np.nonzero(yt == SHIRT)[0], tsel)
tees = rest[yb[rest] == TEE]
res = {}
examples = []
print("  20 target shirts, each attacked on its own; poisons are T-shirt photos labelled T-shirt")
print("  poisons   kind             target called T-shirt   feature dist.  pixel dist.   other shirts right")
for k in (1, 5):
    for kind in ("collision", "noise control"):
        hits, fds, pds, others = 0, [], [], []
        for j, t in enumerate(tsel):
            target = sec.to_tensor(xt[t:t + 1])
            base = sec.to_tensor(xb[gen.choice(tees, k, replace=False)])
            if kind == "collision":
                pz, fd, pdist = P.collide(net, base, target, beta=0.05, steps=300, lr=0.01)
                if k == 1 and j < 3:
                    examples.append((target, base, pz))
            else:
                g = torch.Generator().manual_seed(int(t))
                noise = torch.randn(base.shape, generator=g)
                scale = torch.as_tensor(res[(k, "collision")][3]).float()
                pz = (base + noise * (scale / noise.flatten(1).norm(dim=1)).view(-1, 1, 1, 1)).clamp(0, 1)
                with torch.no_grad():
                    fd = (net.features(pz) - net.features(target)).norm(dim=1).numpy()
                pdist = (pz - base).flatten(1).norm(dim=1).numpy()
            with torch.no_grad():
                fp = net.features(pz)
            h = P.retrain_head(torch.cat([Fs, fp]), torch.cat([ys, torch.full((k,), TEE)]), epochs=300, lr=0.01,
                               seed=7)
            hits += int(h(Ft[t:t + 1]).argmax(1).item() == TEE)
            fds.append(fd.mean())
            pds.append(pdist)
            others.append((h(Ft[other_shirts]).argmax(1).numpy() == SHIRT).mean())
        res[(k, kind)] = (hits / 20, np.mean(fds), np.mean(np.concatenate(pds)), np.mean(np.concatenate(pds)))
        print("  %d         %-15s  %5.0f%% (%2d of 20)        %6.2f        %5.2f        %.1f%% (clean %.1f%%)"
              % (k, kind, 100 * hits / 20, hits, np.mean(fds), np.mean(np.concatenate(pds)), 100 * np.mean(others),
                 100 * (pred0[other_shirts] == SHIRT).mean()))

print("  the clean-up in feature space against five poisons a target:")
print("  k    targets still called T-shirt   poisons removed   clean photos removed")
for kk in (3, 11, 25):
    hits, rem, lost = 0, [], []
    for t in tsel:
        target = sec.to_tensor(xt[t:t + 1])
        base = sec.to_tensor(xb[gen.choice(tees, 5, replace=False)])
        pz, _, _ = P.collide(net, base, target, beta=0.05, steps=300, lr=0.01)
        with torch.no_grad():
            fp = net.features(pz)
        Fa, ya = torch.cat([Fs, fp]), torch.cat([ys, torch.full((5,), TEE)])
        keep = P.knn_sanitise(Fa.numpy(), ya.numpy(), k=kk)
        h = P.retrain_head(Fa[keep], ya[keep], epochs=300, lr=0.01, seed=7)
        hits += int(h(Ft[t:t + 1]).argmax(1).item() == TEE)
        rem.append((~keep[-5:]).mean())
        lost.append((~keep[:-5]).mean())
    print("  %-3d  %5.0f%% (%2d of 20)              %5.1f%%            %4.1f%%"
          % (kk, 100 * hits / 20, hits, 100 * np.mean(rem), 100 * np.mean(lost)))

# ------------------------------------------------------------------ charts
fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.4))
for j, kind in enumerate(("random", "targeted")):
    r = [x for x in rows if x[0] == kind]
    ax[0].plot([x[1] for x in r], [100 * x[2] for x in r], marker="os"[j], ls=labplot.LINES[0],
               color=labplot.PALETTE[j], label=kind + " flips")
    ax[0].plot([x[1] for x in r], [100 * x[3] for x in r], marker="os"[j], ls=labplot.LINES[1], mfc="white",
               color=labplot.PALETTE[j], label=kind + ", after clean-up")
ax[0].axhline(100 * acc0, color="grey", lw=0.8, ls=":")
ax[0].set_xlabel("share of training labels flipped")
ax[0].set_ylabel("test accuracy (%)")
ax[0].set_title("Flipped labels")
ax[0].legend(fontsize=8)
ns = (1, 3, 10, 30)
for j, kind in enumerate(("linear", "trees")):
    ax[1].plot(ns, [100 * copies[(kind, n)][0] for n in ns], marker="os"[j], ls=labplot.LINES[0],
               color=labplot.PALETTE[j], label=kind + ", no defence")
    ax[1].plot(ns, [100 * copies[(kind, n)][1] for n in ns], marker="os"[j], mfc="white", ls=labplot.LINES[1],
               color=labplot.PALETTE[j], label=kind + ", after clean-up")
ax[1].set_xscale("log")
ax[1].set_xticks(ns, [str(n) for n in ns])
ax[1].set_xlabel("near copies of the target food, labelled good")
ax[1].set_ylabel("targets now graded good (%)")
ax[1].set_title("A cluster of near copies")
ax[1].legend(fontsize=8)
labplot.save(fig, "lab07_poison")

fig, ax = plt.subplots(3, 4, figsize=(6.4, 5.0))
for i, (t, b, pz) in enumerate(examples):
    d = (pz - b)[0, 0].numpy()
    for j, (img, title) in enumerate(((t[0, 0], "target shirt"), (b[0, 0], "base T-shirt"),
                                      (pz[0, 0], "poison"), (None, "poison - base"))):
        a = ax[i, j]
        if img is None:
            v = np.abs(d).max()
            a.imshow(d, cmap="gray", vmin=-v, vmax=v)
        else:
            a.imshow(img.numpy(), cmap="gray", vmin=0, vmax=1)
        a.set_xticks([])
        a.set_yticks([])
        a.grid(False)
        if i == 0:
            a.set_title(title, fontsize=9)
labplot.save(fig, "lab07_collision")
