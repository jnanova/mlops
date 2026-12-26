"""show_mia.py (Lab 10): membership inference against a small network, done properly.

A pool of 5,000 photos; the target network trains on a random half of it (the members) and never sees the other
half (the non-members). Ten shadow networks train on other random halves, each photo in exactly five of them.
Three attacks: a threshold on the loss, LiRA with OUT shadows only, LiRA with IN and OUT shadows; each judged by its
ROC curve, its AUC and its true-positive rate at false-positive rates of 0.1% and 1%. Then the same with a target
(and shadows) trained with random shifts of the photos and stopped after 6 epochs instead of 30. Every network
trains with Adam in batches of 32.
Prints the numbers and saves the charts in out/."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import mia as M  # noqa: E402

sec.seed(10)
sec.threads()
labplot.setup()
t0 = time.time()
xb, yb = sec.fashion("B")
xt, yt = sec.fashion("test")
N, K = 5000, 10
X, Y = sec.to_tensor(xb[:N]), torch.as_tensor(yb[:N])
Xtest, Ytest = sec.to_tensor(xt[:2000]), torch.as_tensor(yt[:2000])
g = np.random.default_rng(10)
member = np.zeros(N, dtype=bool)
member[g.permutation(N)[:N // 2]] = True
masks = M.shadow_masks(N, K, g)


def shift(xb_, gen):
    """Random shifts of up to 2 pixels in each direction (one shift a batch, the same for all its photos)."""
    dx, dy = (torch.randint(-2, 3, (2,), generator=gen)).tolist()
    return torch.roll(xb_, shifts=(dy, dx), dims=(2, 3))


RECIPES = {"plain (30 epochs)": dict(epochs=30, augment=None),
           "shifts, 6 epochs": dict(epochs=6, augment=shift)}


def train_on(sel, recipe, seed):
    torch.manual_seed(seed)
    m = sec.Net(c1=8, c2=16, hidden=64)
    idx = torch.as_tensor(np.nonzero(sel)[0])
    sec.train(m, X[idx], Y[idx], epochs=recipe["epochs"], batch=32, lr=2e-3, seed_=seed, augment=recipe["augment"])
    for p in m.parameters():
        p.requires_grad_(False)
    return m


results, curves, exposed = {}, {}, None
for rname, recipe in RECIPES.items():
    target = train_on(member, recipe, 1000)
    acc_in = sec.accuracy(target, X[member], Y[member])
    acc_out = sec.accuracy(target, X[~member], Y[~member])
    print("%s: the target is right on %.1f%% of its members, %.1f%% of the non-members, %.1f%% of the test photos"
          % (rname, 100 * acc_in, 100 * acc_out, 100 * sec.accuracy(target, Xtest, Ytest)))
    phi_sh = np.stack([M.phi(train_on(masks[k], recipe, 1001 + k), X, Y) for k in range(K)])
    phi_t = M.phi(target, X, Y)
    scores = {"loss threshold": M.loss_scores(target, X, Y),
              "LiRA, OUT shadows": M.lira_offline(phi_t, phi_sh, masks),
              "LiRA, IN and OUT": M.lira_online(phi_t, phi_sh, masks)}
    print("  attack                AUC     TPR at 0.1% FPR   TPR at 1% FPR")
    for a, s in scores.items():
        f, t = M.roc(s[member], s[~member])
        results[(rname, a)] = (M.auc(f, t), M.tpr_at(f, t, 0.001), M.tpr_at(f, t, 0.01))
        curves[(rname, a)] = (f, t)
        print("  %-20s  %.3f    %5.1f%%            %5.1f%%" % (a, *[x if i == 0 else 100 * x for i, x in
                                                                    enumerate(results[(rname, a)])]))
    if exposed is None:
        s = scores["LiRA, IN and OUT"]
        top = np.argsort(-np.where(member, s, -np.inf))[:6]
        mu_out = np.nanmean(np.where(~masks, phi_sh, np.nan), 0)
        exposed = [(i, phi_t[i], mu_out[i]) for i in top]
        print("  the six most exposed members (class, the target's phi, the OUT shadows' mean phi):")
        for i, a, b in exposed:
            print("    photo %4d  %-12s %6.2f  %6.2f" % (i, sec.CLASSES[int(Y[i])], a, b))
print("(%d networks trained in %.0f s)" % (2 * (K + 1), time.time() - t0))

# ------------------------------------------------------------------ charts
fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.8))
for j, rname in enumerate(RECIPES):
    a = ax[j]
    for k, att in enumerate(("loss threshold", "LiRA, OUT shadows", "LiRA, IN and OUT")):
        f, t = curves[(rname, att)]
        a.plot(np.maximum(f, 1e-4), np.maximum(t, 1e-4), ls=labplot.LINES[k], color=labplot.PALETTE[k],
               label="%s (AUC %.2f)" % (att, results[(rname, att)][0]))
    a.plot([1e-4, 1], [1e-4, 1], color="grey", lw=0.8, ls=":", label="guessing")
    a.set_xscale("log")
    a.set_yscale("log")
    a.set_xlim(4e-4, 1)
    a.set_ylim(4e-4, 1)
    a.set_xlabel("false-positive rate")
    a.set_ylabel("true-positive rate")
    a.set_title(rname)
    a.legend(fontsize=7, loc="lower right")
labplot.save(fig, "lab10_roc")
fig, ax = plt.subplots(1, 6, figsize=(7.0, 1.7))
for a, (i, p, q) in zip(ax, exposed):
    a.imshow(X[i, 0].numpy(), cmap="gray", vmin=0, vmax=1)
    a.set_title("%s\n%.1f vs %.1f" % (sec.CLASSES[int(Y[i])], p, q), fontsize=7)
    a.set_xticks([])
    a.set_yticks([])
    a.grid(False)
labplot.save(fig, "lab10_exposed")
