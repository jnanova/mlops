"""show_blackbox.py (Lab 3): attacks without the weights. Transfer from the surrogate (PGD that stops at the first
wrong label, PGD that runs to the end, MI-FGSM) against the white-box attack; NES through a service that returns
probabilities, exact and rounded; RayS through a service that returns only labels, against the smallest budget a
white-box attack finds; and a detector of attack queries.
Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import advlib  # noqa: E402
import blackbox as BB  # noqa: E402

sec.seed(3)
sec.threads()
labplot.setup()
target = sec.load_net("fashion_cnn")
surrogate = sec.load_net("fashion_surrogate")
for m in (target, surrogate):
    for p in m.parameters():
        p.requires_grad_(False)
xt, yt = sec.fashion("test")
X, Y = sec.to_tensor(xt[:1000]), torch.as_tensor(yt[:1000])
g = torch.Generator().manual_seed(3)
with torch.no_grad():
    ok_t = target(X).argmax(1) == Y
print("target %.1f%%, surrogate %.1f%% on these 1,000 test images; %d agree on the label"
      % (100 * ok_t.float().mean(), 100 * sec.accuracy(surrogate, X, Y),
         int((target(X).argmax(1) == surrogate(X).argmax(1)).sum())))


def fooled(xa):
    with torch.no_grad():
        return ((target(xa).argmax(1) != Y) & ok_t).sum().item() / ok_t.sum().item()


def pgd_to_end(model, x, y, eps, steps=10):
    """PGD from x that keeps raising the cross-entropy for all its steps (advlib.pgd stops each image at the first
    point that is misclassified, which is right for measuring robustness and wrong for transfer)."""
    xa = x.clone()
    for _ in range(steps):
        xa.requires_grad_(True)
        gr, = torch.autograd.grad(torch.nn.functional.cross_entropy(model(xa), y, reduction="sum"), xa)
        xa = advlib.project(xa.detach() + eps / 4 * gr.sign(), x, eps)
    return xa


print("share of the images the target gets right that each attack makes it get wrong:")
print("  eps    white-box PGD   transfer: PGD (first wrong label)   PGD (to the end)   MI-FGSM")
rows = []
for e in (0.05, 0.10, 0.15):
    wb = fooled(advlib.pgd(target, X, Y, e, e / 4, 20, gen=g))
    tp = fooled(advlib.pgd(surrogate, X, Y, e, e / 4, 20, gen=g))
    te = fooled(pgd_to_end(surrogate, X, Y, e))
    tm = fooled(BB.mi_fgsm(surrogate, X, Y, e, steps=10, mu=1.0))
    rows.append((e, wb, tp, te, tm))
    print("  %.2f   %6.1f%%                    %6.1f%%                %6.1f%%        %6.1f%%"
          % (e, 100 * wb, 100 * tp, 100 * te, 100 * tm))

# NES through the score service, on the first 50 images the target gets right
idx = ok_t.nonzero().squeeze(1)[:50]
xs, ys = X[idx], Y[idx]
counter = {"n": 0}


def score_exact(xb):
    counter["n"] += len(xb)
    with torch.no_grad():
        return torch.softmax(target(xb), 1)


def score_rounded(xb, digits=2):
    counter["n"] += len(xb)
    with torch.no_grad():
        return torch.round(torch.softmax(target(xb), 1) * 10 ** digits) / 10 ** digits


nes = {}
for name, fn in (("exact probabilities", score_exact), ("rounded to 2 decimals", score_rounded)):
    counter["n"] = 0
    with sec.Timer() as t:
        xa, q, ok = BB.nes_attack(fn, xs, ys, 0.10, 0.01, 60, sigma=0.01, n=25, gen=g)
    nes[name] = (q.numpy(), ok.numpy())
    print("NES, eps 0.10, %s: %d of 50 fooled; queries per fooled image: median %d, 90th percentile %d;"
          % (name, ok.sum(), np.median(q[ok].numpy()) if ok.any() else 0,
             np.quantile(q[ok].numpy(), 0.9) if ok.any() else 0))
    print("   %d queries in all (%.0f s)" % (counter["n"], t.seconds))

# RayS through the label service, on 20 images, against the white-box smallest budget
M = 20
calls = {"n": 0}


def label_of(xb):
    calls["n"] += 1
    with torch.no_grad():
        return int(target(xb.unsqueeze(0)).argmax(1)[0])


wb_eps = advlib.smallest_eps(target, xs[:M], ys[:M], lambda m, x, y, e: advlib.pgd(m, x, y, e, e / 4, 20, gen=g),
                             hi=0.5, iters=10).numpy()
ray_r = {b: [] for b in (100, 1000, 3000)}
with sec.Timer() as t:
    for i in range(M):
        for b in ray_r:
            _, r, q = BB.rays(label_of, xs[i], int(ys[i]), budget=b, r_max=1.0, tol=1e-3, gen=g)
            ray_r[b].append(r)
print("RayS with labels only, %d images: median L-inf radius found after 100, 1,000 and 3,000 queries: %s;"
      % (M, ", ".join("%.3f" % np.median(ray_r[b]) for b in ray_r)))
print("   white-box PGD's smallest budget: median %.3f (%.0f s)" % (np.median(wb_eps), t.seconds))
ratio = np.array(ray_r[3000]) / wb_eps
print("  after 3,000 queries the label-only radius is %.2f times the white-box one (median)" % np.median(ratio))

fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.3))
es = [r[0] for r in rows]
for j, (lab, mk) in enumerate((("white-box PGD", "o"), ("transfer, PGD (first wrong label)", "s"),
                                ("transfer, PGD (to the end)", "^"), ("transfer, MI-FGSM", "d"))):
    ax[0].plot(es, [100 * r[j + 1] for r in rows], marker=mk, ls=labplot.LINES[j], color=labplot.PALETTE[j],
               label=lab)
ax[0].set(xlabel="budget eps (L-infinity)", ylabel="images fooled (%)", title="White-box and transfer", ylim=(0, 100))
ax[0].legend()
for j, (name, (q, ok)) in enumerate(nes.items()):
    qs = np.sort(q[ok])
    ax[1].step(qs, 100 * np.arange(1, len(qs) + 1) / len(q), where="post", color=labplot.PALETTE[j + 3],
               ls=labplot.LINES[j], label="NES, " + name)
ax[1].set(xlabel="queries", ylabel="images fooled (%)", title="Scores only: NES, eps 0.10", xscale="log",
          ylim=(0, 100))
ax[1].legend()
labplot.save(fig, "lab03_blackbox")

# a detector of attack queries: benign traffic against one NES attack
det = BB.QueryDetector(window=1000, k=10, threshold=float("inf"))
order = torch.randperm(10000, generator=g)
xt_all = sec.to_tensor(xt)
benign = []
for i in order[:1500]:
    benign.append(det.score(xt_all[i]))         # the distance to the stored queries, before this one is stored
    det.check(xt_all[i])
thr = float(np.quantile(benign[200:], 0.001))
print("benign stream of 1,500 different test images: the 0.1%% quantile of the k-NN distance is %.3f: the threshold"
      % thr)
det = BB.QueryDetector(window=1000, k=10, threshold=thr)
fp = sum(det.check(xt_all[i]) for i in order[1500:3500])
print("another 2,000 benign images: %d flagged (%.2f%%)" % (fp, 100 * fp / 2000))
det = BB.QueryDetector(window=1000, k=10, threshold=thr)
logq = []


def score_logged(xb):
    for x1 in xb:
        logq.append(det.check(x1))
    with torch.no_grad():
        return torch.softmax(target(xb), 1)


BB.nes_attack(score_logged, xs[:1], ys[:1], 0.10, 0.01, 60, sigma=0.01, n=25, gen=g)
first = logq.index(True) if True in logq else -1
print("one NES attack: %d queries, %d flagged (%.1f%%); the first flag at query %d"
      % (len(logq), sum(logq), 100 * sum(logq) / len(logq), first + 1))
