"""show_certify.py (Lab 5): certificates. Three small fully connected networks (trained normally, with PGD, and
with interval bounds) compared by attack and by certificate; then randomised smoothing of the course's noise-trained
networks: certified accuracy against the L2 radius. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from scipy.stats import norm  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import sec  # noqa: E402
import labplot  # noqa: E402
import advlib  # noqa: E402
import certify as C  # noqa: E402

sec.seed(5)
sec.threads()
labplot.setup()
xa_, ya_ = sec.fashion("A")
XA, YA = sec.to_tensor(xa_[:10000]), torch.as_tensor(ya_[:10000])
xt, yt = sec.fashion("test")
X, Y = sec.to_tensor(xt[:1000]), torch.as_tensor(yt[:1000])
g = torch.Generator().manual_seed(5)
EPOCHS = 6


def fit(kind):
    sec.seed(50)
    m = C.MLP((784, 256, 256, 10))
    opt = torch.optim.Adam(m.parameters(), lr=1e-3)
    for ep in range(EPOCHS):
        perm = torch.randperm(len(XA), generator=g)
        ramp = min(1.0, (ep + 1) / (EPOCHS - 2))           # the budget grows over the first epochs, then stays
        for i in range(0, len(XA), 128):
            idx = perm[i:i + 128]
            xb, yb = XA[idx], YA[idx]
            if kind == "PGD":
                m.eval()
                xb = advlib.pgd(m, xb, yb, 0.1 * ramp, 0.025 * ramp, 7, gen=g)
                m.train()
                loss = F.cross_entropy(m(xb), yb)
            elif kind == "IBP":
                loss = C.ibp_loss(m, xb, yb, 0.1 * ramp, kappa=1.0 - 0.5 * ramp)
            else:
                loss = F.cross_entropy(m(xb), yb)
            opt.zero_grad()
            loss.backward()
            opt.step()
    m.eval()
    for p in m.parameters():
        p.requires_grad_(False)
    return m


EPS = [0.02, 0.05, 0.10]
table = {}
print("interval bounds through three small networks, trained in three ways (%d epochs each), on %d test photos:"
      % (EPOCHS, len(X)))
print("  training   time   clean   " + "   ".join("eps %.2f: PGD-40  certified" % e for e in EPS))
for kind in ("standard", "PGD", "IBP"):
    with sec.Timer() as t:
        m = fit(kind)
    clean = sec.accuracy(m, X, Y)
    emp = [advlib.robust_accuracy(m, X, Y, lambda mm, x, y, e=e: advlib.pgd(mm, x, y, e, e / 4, 40, gen=g))
           for e in EPS]
    cert = [C.ibp_certified(m, X, Y, e).float().mean().item() for e in EPS]
    table[kind] = (clean, emp, cert)
    print("  %-8s %4.0f s  %5.1f%%   " % (kind, t.seconds, 100 * clean)
          + "   ".join("          %5.1f%%    %5.1f%%" % (100 * a, 100 * c) for a, c in zip(emp, cert)))

# randomised smoothing
N_IMG, N0, N, ALPHA = 500, 100, 1000, 0.001
RADII = np.linspace(0, 1.5, 31)
curves = {}
for name, sigma in (("fashion_noise025", 0.25), ("fashion_noise050", 0.50), ("fashion_cnn", 0.25)):
    model = sec.load_net(name)
    out = []
    with sec.Timer() as t:
        for i in range(N_IMG):
            c, r = C.smooth_certify(model, X[i], sigma, N0, N, ALPHA, g)
            out.append((c, r))
    c = np.array([o[0] for o in out])
    r = np.array([o[1] for o in out])
    right = c == Y[:N_IMG].numpy()
    curves[(name, sigma)] = [(right & (r >= rad)).mean() for rad in RADII]
    pred = [C.smooth_predict(model, X[i], sigma, N, ALPHA, g) for i in range(100)]
    acc_pred = np.mean(np.array(pred) == Y[:100].numpy())
    abst = np.mean(np.array(pred) == -1)
    rmax = sigma * float(norm.ppf(ALPHA ** (1 / N)))
    print("%s smoothed with sigma %.2f (%d images, n0 %d, n %d, alpha %.3f, %.0f s)"
          % (name, sigma, N_IMG, N0, N, ALPHA, t.seconds))
    print("   certified accuracy at L2 radius " + ", ".join("%.2f: %.1f%%" % (rad, 100 * (right & (r >= rad)).mean())
                                                         for rad in (0.0, 0.25, 0.5, 0.75, 1.0)))
    print("   CERTIFY abstains on %.1f%%; the largest radius possible with n %d is %.2f"
          % (100 * (c == -1).mean(), N, rmax))
    print("   PREDICT on 100 images: %.0f%% right, %.0f%% abstained" % (100 * acc_pred, 100 * abst))

fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.4))
w = 0.26
for j, kind in enumerate(table):
    clean, emp, cert = table[kind]
    xs = np.arange(len(EPS)) + (j - 1) * w
    ax[0].bar(xs, [100 * v for v in emp], w * 0.9, color=labplot.PALETTE[j], alpha=0.45, label=kind + ": PGD-40")
    ax[0].bar(xs, [100 * v for v in cert], w * 0.9, color=labplot.PALETTE[j], hatch="//", edgecolor="black",
              label=kind + ": certified")
ax[0].set_xticks(range(len(EPS)), ["eps %.2f" % e for e in EPS])
ax[0].set(ylabel="accuracy (%)", title="Attacked and certified (L-infinity, IBP)", ylim=(0, 100))
ax[0].legend(fontsize=7, ncol=2)
for j, (key, cv) in enumerate(curves.items()):
    lab = "%s, sigma %.2f" % key
    ax[1].plot(RADII, [100 * v for v in cv], color=labplot.PALETTE[j + 3], ls=labplot.LINES[j], label=lab)
ax[1].set(xlabel="L2 radius", ylabel="certified accuracy (%)", title="Randomised smoothing", ylim=(0, 100))
ax[1].legend(fontsize=8)
labplot.save(fig, "lab05_certify")
