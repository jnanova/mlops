"""show_advtrain.py (Lab 4): adversarial training and an honest evaluation. One short epoch of PGD training of the
standard target; the course's robust network (ten epochs of PGD training) evaluated with stronger and stronger
attacks; the quantising defence, which fools PGD and falls to BPDA, and what the sanity checks say about it; the
gradients of the two networks as pictures. Prints the numbers and saves the charts in out/."""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import advlib  # noqa: E402
import robust as R  # noqa: E402

sec.seed(4)
sec.threads()
labplot.setup()
std = sec.load_net("fashion_cnn")
rob = sec.load_net("fashion_cnn_at")
sur = sec.load_net("fashion_surrogate")
for m in (std, rob, sur):
    for p in m.parameters():
        p.requires_grad_(False)
xt, yt = sec.fashion("test")
X, Y = sec.to_tensor(xt[:1000]), torch.as_tensor(yt[:1000])
g = torch.Generator().manual_seed(4)


def ra(model, eps, steps=20, loss="ce", n=1000):
    return advlib.robust_accuracy(model, X[:n], Y[:n],
                                  lambda m, x, y: advlib.pgd(m, x, y, eps, eps / 4, steps, loss=loss, gen=g))


# 1. one short epoch of PGD training, from the standard target
xa_, ya_ = sec.fashion("A")
XA, YA = sec.to_tensor(xa_[:6000]), torch.as_tensor(ya_[:6000])
quick = copy.deepcopy(std)
for p in quick.parameters():
    p.requires_grad_(True)
opt = torch.optim.Adam(quick.parameters(), lr=5e-4)
with sec.Timer() as t:
    loss = R.pgd_train_epoch(quick, opt, XA, YA, 0.1, 0.025, 7, batch=128, gen=g)
for p in quick.parameters():
    p.requires_grad_(False)
print("one epoch of PGD training (6,000 images, 7 steps, eps 0.1) from the standard target: loss %.3f (%.0f s)"
      % (loss, t.seconds))
print("  %-28s clean %5.1f%%   PGD-20 at 0.10: %5.1f%%" % ("standard target", 100 * sec.accuracy(std, X, Y),
                                                         100 * ra(std, 0.1)))
print("  %-28s clean %5.1f%%   PGD-20 at 0.10: %5.1f%%" % ("after one short epoch", 100 * sec.accuracy(quick, X, Y),
                                                         100 * ra(quick, 0.1)))

# 2. the course's robust network, under attacks of growing strength
print("the course's robust network (10 epochs of PGD training on 30,000 images):")
print("  clean accuracy %.1f%% (standard %.1f%%)" % (100 * sec.accuracy(rob, X, Y), 100 * sec.accuracy(std, X, Y)))
EPS = [0.0, 0.05, 0.10, 0.15, 0.20]
curves = {}
for name, model in (("standard", std), ("robust", rob)):
    curves[name] = [sec.accuracy(model, X, Y) if e == 0 else ra(model, e) for e in EPS]
    print("  %-9s PGD-20: " % name + "  ".join("%.2f:%5.1f%%" % (e, 100 * a) for e, a in zip(EPS, curves[name])))


def survives(model, attack, n=1000, batch=500):
    """For each of the first n test images: is it still classified correctly after the attack?"""
    out = []
    for i in range(0, n, batch):
        xa = attack(model, X[i:i + batch], Y[i:i + batch])
        with torch.no_grad():
            out.append(model(xa).argmax(1) == Y[i:i + batch])
    return torch.cat(out)


alive = {}
for steps, loss in ((20, "ce"), (100, "ce"), (100, "margin")):
    alive[(steps, loss)] = survives(rob, lambda m, x, y, s=steps, lo=loss: advlib.pgd(m, x, y, 0.1, 0.025, s, loss=lo,
                                                                                       gen=g))
    print("  robust, eps 0.10, PGD-%d with the %s loss: %.1f%%"
          % (steps, "cross-entropy" if loss == "ce" else "margin", 100 * alive[(steps, loss)].float().mean()))
best = torch.stack(list(alive.values())).all(0).float().mean().item()     # an image counts only if it survives all
tr = advlib.robust_accuracy(rob, X, Y, lambda m, x, y: advlib.pgd(sur, x, y, 0.1, 0.025, 20, gen=g))
print("  robust, eps 0.10, transfer from the surrogate: %.1f%%; images that survive all three white-box attacks: "
      "%.1f%%" % (100 * tr, 100 * best))

# 3. the quantising defence
quant = R.Quantise(std, levels=4)
quant_b = R.Quantise(std, levels=4, bpda=True)
noise = lambda m, x, y: (x + (torch.rand(x.shape, generator=g) * 2 - 1) * 0.1).clamp(0, 1)  # noqa: E731
res = dict(clean=sec.accuracy(quant, X, Y),
           pgd={s: advlib.robust_accuracy(quant, X, Y, lambda m, x, y, s=s: advlib.pgd(m, x, y, 0.1, 0.025, s, gen=g))
                for s in (10, 100)},
           noise=advlib.robust_accuracy(quant, X, Y, noise),
           transfer=advlib.robust_accuracy(quant, X, Y, lambda m, x, y: advlib.pgd(sur, x, y, 0.1, 0.025, 20, gen=g)),
           large_eps=advlib.robust_accuracy(quant, X, Y, lambda m, x, y: advlib.pgd(m, x, y, 0.5, 0.1, 20, gen=g)))
bpda = advlib.robust_accuracy(quant, X, Y, lambda m, x, y: advlib.pgd(quant_b, x, y, 0.1, 0.025, 20, gen=g))
print("the quantising defence (4 grey levels) on the standard target, eps 0.10:")
print("  clean %.1f%%; PGD-10 %.1f%%, PGD-100 %.1f%%; uniform noise %.1f%%; transfer %.1f%%; PGD at eps 0.5 %.1f%%"
      % (100 * res["clean"], 100 * res["pgd"][10], 100 * res["pgd"][100], 100 * res["noise"], 100 * res["transfer"],
         100 * res["large_eps"]))
print("  PGD-20 with BPDA (the rounding's gradient taken as the identity's): %.1f%%" % (100 * bpda))
print("  sanity checks of the PGD evaluation:")
for w in R.sanity(res) or ["none"]:
    print("    - " + w)
rres = dict(clean=sec.accuracy(rob, X, Y), pgd={20: alive[(20, "ce")].float().mean().item(),
                                               100: alive[(100, "ce")].float().mean().item()},
            noise=advlib.robust_accuracy(rob, X, Y, noise), transfer=tr,
            large_eps=ra(rob, 0.5, 20))
print("  sanity checks of the robust network's evaluation: %s" % ("; ".join(R.sanity(rres)) or "none"))

# 4. TRADES on the same short budget
tr_model = copy.deepcopy(std)
for p in tr_model.parameters():
    p.requires_grad_(True)
opt = torch.optim.Adam(tr_model.parameters(), lr=5e-4)
perm = torch.randperm(len(XA), generator=g)
with sec.Timer() as t:
    for i in range(0, len(XA), 128):
        idx = perm[i:i + 128]
        tr_model.eval()
        loss = R.trades_loss(tr_model, XA[idx], YA[idx], 0.1, 0.025, 7, beta=6.0, gen=g)
        tr_model.train()
        opt.zero_grad()
        loss.backward()
        opt.step()
tr_model.eval()
for p in tr_model.parameters():
    p.requires_grad_(False)
print("one short epoch of TRADES (beta 6) instead: clean %.1f%%, PGD-20 at 0.10 %.1f%% (%.0f s)"
      % (100 * sec.accuracy(tr_model, X, Y), 100 * ra(tr_model, 0.1), t.seconds))

fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.3))
for j, name in enumerate(curves):
    ax[0].plot(EPS, [100 * v for v in curves[name]], marker="os"[j], ls=labplot.LINES[j], color=labplot.PALETTE[j],
               label=name + " network")
ax[0].set(xlabel="budget eps (L-infinity)", ylabel="robust accuracy (%)", title="PGD-20 against two networks",
          ylim=(0, 100))
ax[0].legend()
labels = ["PGD-10", "PGD-100", "noise", "transfer", "BPDA"]
vals = [res["pgd"][10], res["pgd"][100], res["noise"], res["transfer"], bpda]
ax[1].bar(labels, [100 * v for v in vals], color=[labplot.PALETTE[k] for k in (5, 5, 1, 2, 3)],
          hatch=["", "", "//", "..", "xx"])
ax[1].set(ylabel="accuracy under attack (%)", title="The quantising defence at eps 0.10", ylim=(0, 100))
labplot.save(fig, "lab04_robust")

# the input gradients of the two networks
xs, ys = X[:5].clone(), Y[:5]
fig, ax = plt.subplots(3, 5, figsize=(7.5, 4.8))
for r, (lab, model) in enumerate((("image", None), ("standard", std), ("robust", rob))):
    if model is None:
        pics = xs[:, 0].numpy()
    else:
        xx = xs.clone().requires_grad_(True)
        F.cross_entropy(model(xx), ys).backward()
        pics = xx.grad[:, 0].numpy()
    for c in range(5):
        a = ax[r, c]
        if model is None:
            a.imshow(pics[c], cmap="gray", vmin=0, vmax=1)
        else:
            v = np.abs(pics[c]).max()
            a.imshow(pics[c], cmap="gray", vmin=-v, vmax=v)          # mid-grey 0, white +, black -
        a.set_xticks([])
        a.set_yticks([])
        a.grid(False)
        if c == 0:
            a.set_ylabel(lab, fontsize=9)
labplot.save(fig, "lab04_gradients")
