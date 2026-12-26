"""show_whitebox.py (Lab 2): white-box attacks on the target. Robust accuracy against the budget for FGSM and PGD
(cross-entropy and margin losses) in L-infinity, and for PGD in L2; PGD with more and more steps; adversarial images
and their changes; the smallest budget that changes each decision; a targeted attack towards one class. Prints the
numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import attacks as A  # noqa: E402

sec.seed(2)
sec.threads()
labplot.setup()
model = sec.load_net("fashion_cnn")
for p in model.parameters():
    p.requires_grad_(False)                     # the attacker differentiates with respect to the image only
xt, yt = sec.fashion("test")
N = 1000
X, Y = sec.to_tensor(xt[:N]), torch.as_tensor(yt[:N])
print("the target on the first %d test images: clean accuracy %.1f%%" % (N, 100 * sec.accuracy(model, X, Y)))
g = torch.Generator().manual_seed(2)

EPS = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.15, 0.20]
attacks = {
    "FGSM": lambda e: (lambda m, x, y: A.fgsm(m, x, y, e)),
    "PGD, cross-entropy": lambda e: (lambda m, x, y: A.pgd(m, x, y, e, e / 4, 20, gen=g)),
    "PGD, margin loss": lambda e: (lambda m, x, y: A.pgd(m, x, y, e, e / 4, 20, loss="margin", gen=g)),
}
curves = {}
print("%-19s " % "budget (L-inf)" + "".join("%7.2f" % e for e in EPS))
for name, make in attacks.items():
    with sec.Timer() as t:
        curves[name] = [A.robust_accuracy(model, X, Y, make(e)) if e > 0 else sec.accuracy(model, X, Y) for e in EPS]
    print("%-19s " % name + "".join("%6.1f%%" % (100 * a) for a in curves[name]) + "   (%.0f s)" % t.seconds)
EPS2 = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]
l2 = [A.robust_accuracy(model, X, Y, lambda m, x, y, e=e: A.pgd(m, x, y, e, e / 4, 20, norm="l2", gen=g))
      if e > 0 else sec.accuracy(model, X, Y) for e in EPS2]
print("%-19s " % "budget (L2)" + "".join("%7.1f" % e for e in EPS2))
print("%-19s " % "PGD in L2" + "".join("%6.1f%%" % (100 * a) for a in l2))
print("(an L2 budget of 1.0 is, for example, 0.036 on every pixel, or 0.5 on four pixels)")

print("PGD at eps 0.06 with more steps (step size eps/4), robust accuracy:")
for s in (1, 2, 5, 10, 20, 50, 100):
    a = A.robust_accuracy(model, X, Y, lambda m, x, y: A.pgd(m, x, y, 0.06, 0.015, s, gen=g))
    print("  %3d steps: %5.1f%%" % (s, 100 * a))

fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.4))
for i, (name, c) in enumerate(curves.items()):
    ax[0].plot(EPS, [100 * v for v in c], color=labplot.PALETTE[i], ls=labplot.LINES[i], marker="osd"[i], label=name)
ax[0].set(xlabel="budget eps (L-infinity, pixels in [0, 1])", ylabel="robust accuracy (%)",
          title="Attacks in L-infinity", ylim=(0, 100))
ax[0].legend()
ax[1].plot(EPS2, [100 * v for v in l2], color=labplot.PALETTE[3], marker="^")
ax[1].set(xlabel="budget eps (L2)", ylabel="robust accuracy (%)", title="PGD in L2", ylim=(0, 100))
labplot.save(fig, "lab02_robust")

# pictures: four test images, their PGD changes at eps 0.05 and 0.1
idx = [0, 1, 2, 3]
xs, ys = X[idx], Y[idx]
fig, ax = plt.subplots(3, 4, figsize=(7.2, 5.6))
rows = [("clean", xs)]
for e in (0.05, 0.10):
    rows.append(("eps %.2f" % e, A.pgd(model, xs, ys, e, e / 4, 40, gen=g)))
for r, (lab, imgs) in enumerate(rows):
    with torch.no_grad():
        pr = torch.softmax(model(imgs), 1)
    for c in range(4):
        a = ax[r, c]
        a.imshow(imgs[c, 0].numpy(), cmap="gray", vmin=0, vmax=1)
        k = int(pr[c].argmax())
        a.set_title("%s: %s %.0f%%" % (lab, sec.CLASSES[k], 100 * pr[c, k]), fontsize=8)
        a.set_xticks([])
        a.set_yticks([])
        a.grid(False)
labplot.save(fig, "lab02_examples")
for e, xa in zip((0.05, 0.10), [im for _, im in rows[1:]]):     # the attacked images of the chart
    with torch.no_grad():
        pr = torch.softmax(model(xa), 1)
    print("eps %.2f: " % e + "; ".join("%s -> %s (%.0f%%)" % (sec.CLASSES[int(ys[i])],
                                                         sec.CLASSES[int(pr[i].argmax())], 100 * pr[i].max())
                                         for i in range(4)))

# the smallest budget of 200 images
M = 200
atk = lambda m, x, y, e: A.pgd(m, x, y, e, e / 4, 20, gen=g)  # noqa: E731
with sec.Timer() as t:
    se = A.smallest_eps(model, X[:M], Y[:M], atk, hi=0.3, iters=8).numpy()
fin = se[np.isfinite(se) & (se > 0)]
print("smallest L-inf budget (PGD, 20 steps, 8 halvings), %d images: %d already wrong, %d not fooled at 0.3;"
      % (M, (se == 0).sum(), np.isinf(se).sum()))
print("  of the rest: median %.3f, quartiles %.3f and %.3f, largest %.3f; %.0f%% need less than 4/255 = 0.016 "
      "(%.0f s)"
      % (np.median(fin), np.quantile(fin, 0.25), np.quantile(fin, 0.75), fin.max(), 100 * (fin < 4 / 255).mean(),
         t.seconds))
fig, ax = plt.subplots(figsize=(5.6, 3.0))
ax.hist(fin, bins=np.linspace(0, max(0.1, fin.max()), 26), color=labplot.PALETTE[0])
ax.axvline(np.median(fin), color="black", ls="--", label="median %.3f" % np.median(fin))
ax.set(xlabel="smallest successful budget eps (L-infinity)", ylabel="test images",
       title="How far each decision is from changing")
ax.legend()
labplot.save(fig, "lab02_smallest")

# a targeted attack: every image towards "Bag"
tgt = torch.full_like(Y, 8)
keep = Y != 8
for e in (0.05, 0.10, 0.15):
    xa = A.pgd(model, X[keep], Y[keep], e, e / 4, 40, loss="margin", target=tgt[keep], gen=g)
    with torch.no_grad():
        succ = (model(xa).argmax(1) == 8).float()
    by = {sec.CLASSES[c]: succ[Y[keep] == c].mean().item() for c in range(10) if c != 8}
    worst = min(by, key=by.get)
    print("targeted at 'Bag', eps %.2f: %.1f%% reach it; hardest source class %s (%.0f%%)"
          % (e, 100 * succ.mean().item(), worst, 100 * by[worst]))
