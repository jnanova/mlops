"""show_guidance.py (Lab 7): classifier-free guidance from w = 0 (no class) to w = 8, measured by FD (quality),
class accuracy (faithfulness) and diversity within a class; a class steered away from another; and guidance of the
unconditional model by the classifier. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import guidance as G  # noqa: E402

gen.seed(7)
gen.threads()
labplot.setup()
net = gen.load_flow()
clf = gen.load_classifier()
xte, yte = gen.fashion("test")
ref = gen.features(xte, clf)
N = 500
y = torch.arange(N) % 10
fd_test = gen.frechet(gen.features(xte[:N], clf), ref)
d_test = G.diversity(gen.features(xte[:N], clf), yte[:N])
print("test images (%d): FD %.1f, class accuracy %.3f, diversity %.2f" % (
    N, fd_test, G.class_accuracy(xte[:N], yte[:N], clf), d_test))
rows, grids = [], {}
for w in (0.0, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0):
    with gen.Timer() as tm:
        x = G.sample(net, y, w, steps=16, gen=torch.Generator().manual_seed(70))
    imgs = gen.from_unit(x)
    f = gen.features(imgs, clf)
    rows.append((w, gen.frechet(f, ref), G.class_accuracy(imgs, y, clf), G.diversity(f, y.numpy()), tm.seconds))
    grids[w] = imgs[:30]
    print("w = %.1f: FD %6.1f, class accuracy %.3f, diversity %.2f (%.0f s)" % rows[-1])

fig, ax = plt.subplots(1, 3, figsize=(10.4, 3.1))
ws = [r[0] for r in rows]
for k, (lab, ref_v) in enumerate((("FD to the test images", fd_test), ("class accuracy", None),
                                  ("diversity within a class", d_test))):
    ax[k].plot(ws, [r[k + 1] for r in rows], marker="o", color=labplot.PALETTE[k])
    if ref_v is not None:
        ax[k].axhline(ref_v, color="#777777", ls=":", label="test images")
        ax[k].legend()
    ax[k].set(xlabel="guidance scale w", ylabel=lab, title=lab[0].upper() + lab[1:])
labplot.save(fig, "lab07_scale")

fig, ax = plt.subplots(1, 4, figsize=(11, 3.4))
for a, w in zip(ax, (0.0, 1.0, 3.0, 8.0)):
    a.imshow(gen.grid(grids[w], 3), cmap="gray_r")
    a.set_axis_off()
    a.set_title("w = %g" % w)
labplot.save(fig, "lab07_grids")

# steering away: "shirt" guided away from "T-shirt/top"
yy = torch.full((200,), 6)
neg = torch.full((200,), 0)
x_plain = gen.from_unit(G.sample(net, yy, 2.0, gen=torch.Generator().manual_seed(71)))
x_neg = gen.from_unit(G.sample(net, yy, 2.0, gen=torch.Generator().manual_seed(71), neg=neg))
with torch.no_grad():
    p_plain = torch.softmax(clf(gen.to_unit(x_plain)), 1).mean(0)
    p_neg = torch.softmax(clf(gen.to_unit(x_neg)), 1).mean(0)
print("class Shirt, w = 2: mean probability of Shirt / T-shirt %.3f / %.3f; guided away from T-shirt: %.3f / %.3f"
      % (p_plain[6], p_plain[0], p_neg[6], p_neg[0]))
fig, ax = plt.subplots(1, 2, figsize=(8.2, 2.6))
ax[0].imshow(gen.grid(x_plain[:16], 2), cmap="gray_r")
ax[0].set_title("Shirt, w = 2, against no class")
ax[1].imshow(gen.grid(x_neg[:16], 2), cmap="gray_r")
ax[1].set_title("Shirt, w = 2, against T-shirt/top")
for a in ax:
    a.set_axis_off()
labplot.save(fig, "lab07_negative")

# guidance by the classifier, on the unconditional model
rows2 = []
for lam in (0.0, 0.5, 1.0, 2.0):
    x = torch.randn(200, 1, 28, 28, generator=torch.Generator().manual_seed(72))
    target = torch.full((200,), 8)
    ts = torch.linspace(1, 0, 17)
    for t, tn in zip(ts[:-1].tolist(), ts[1:].tolist()):
        x = G.classifier_step(net, clf, x, t, tn, target, lam)
    imgs = gen.from_unit(x)
    rows2.append((lam, G.class_accuracy(imgs, target, clf), imgs[:12]))
    print("classifier guidance towards Bag, lam = %.1f: class accuracy %.3f" % rows2[-1][:2])
fig, ax = plt.subplots(figsize=(7.4, 2.6))
ax.imshow(gen.grid(np.concatenate([r[2] for r in rows2]), 4), cmap="gray_r")
ax.set_axis_off()
ax.set_title("Unconditional model guided by the classifier towards Bag: lam = 0, 0.5, 1, 2 (rows)")
labplot.save(fig, "lab07_classifier")
