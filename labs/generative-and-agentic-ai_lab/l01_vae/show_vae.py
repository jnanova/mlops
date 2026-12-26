"""show_vae.py (Lab 1): VAEs on binarised Fashion-MNIST: a two-dimensional latent space drawn as a map and as a
manifold of images, a 16-dimensional VAE with its samples and interpolations, the importance-weighted
log-likelihood in bits per pixel, and the trade-off of beta. Prints the numbers and saves the charts in out/."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import vae as V  # noqa: E402

gen.seed(1)
gen.threads()
labplot.setup()
xtr, ytr = gen.fashion("train")
xte, yte = gen.fashion("test")
X, XT = V.binarise(xtr), V.binarise(xte)


def fit(d, epochs, beta=1.0, seed=0):
    gen.seed(seed)
    net = V.VAE(d=d)
    with gen.Timer() as tm:
        hist = V.train_vae(net, X, epochs=epochs, beta=beta, gen=torch.Generator().manual_seed(seed))
    with torch.no_grad():
        _, rec, kl = V.neg_elbo(XT, *net(XT, torch.randn(len(XT), d, generator=torch.Generator().manual_seed(9))))
    return net, hist, rec.item(), kl.item(), tm.seconds


print("binarised Fashion-MNIST: %d training and %d test images, %.1f%% of pixels on"
      % (len(X), len(XT), 100 * X.mean().item()))
net2, h2, rec2, kl2, s2 = fit(2, 15, seed=2)
net16, h16, rec16, kl16, s16 = fit(16, 15, seed=16)
for d, h, rec, kl, s in ((2, h2, rec2, kl2, s2), (16, h16, rec16, kl16, s16)):
    print("d = %2d: training -ELBO %.1f after epoch 1, %.1f after epoch 15; test: rec %.1f + KL %.1f = %.1f nats"
          " (%.0f s)" % (d, h[0]["loss"], h[-1]["loss"], rec, kl, rec + kl, s))

# the importance-weighted log-likelihood of 1,000 test images
g = torch.Generator().manual_seed(5)
for k in (1, 10, 100, 1000):
    lp = torch.cat([V.log_px_iw(net16, XT[i:i + 100], k=k, gen=g) for i in range(0, 1000, 100)])
    print("d = 16, k = %4d: log p(x) estimate %.1f nats = %.4f bits per pixel" % (k, lp.mean().item(),
                                                                                -lp.mean().item() / (784 * math.log(2))))

fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.2))
for j, (d, h) in enumerate(((2, h2), (16, h16))):
    ep = np.arange(1, len(h) + 1)
    ax[0].plot(ep, [r["rec"] for r in h], color=labplot.PALETTE[j], ls=labplot.LINES[0], label="rec, d = %d" % d)
    ax[1].plot(ep, [r["kl"] for r in h], color=labplot.PALETTE[j], ls=labplot.LINES[1], label="KL, d = %d" % d)
ax[0].set(xlabel="epoch", ylabel="nats per image", title="Reconstruction term")
ax[1].set(xlabel="epoch", ylabel="nats per image", title="KL term")
for a in ax:
    a.legend()
labplot.save(fig, "lab01_terms")

# the two-dimensional latent space: the means of 5,000 test images, and the images it decodes on a grid
with torch.no_grad():
    mu, _ = net2.encode(XT[:5000])
fig, ax = plt.subplots(figsize=(6.0, 5.0))
marks = ["o", "s", "^", "v", "D", "P", "X", "*", "<", ">"]
cols = labplot.PALETTE + ["#999999", "#8B4513"]
for c in range(10):
    m = yte[:5000] == c
    ax.scatter(mu[m, 0], mu[m, 1], s=5, color=cols[c], marker=marks[c], label=gen.CLASSES[c], alpha=0.7)
ax.set(xlabel="z1", ylabel="z2", title="Latent means of 5,000 test images (d = 2)")
ax.legend(markerscale=2.5, fontsize=7, ncol=2)
labplot.save(fig, "lab01_latent_map")
from statistics import NormalDist  # noqa: E402
qs = [NormalDist().inv_cdf(p) for p in np.linspace(0.05, 0.95, 12)]
zg = torch.tensor([[a, b] for b in reversed(qs) for a in qs], dtype=torch.float32)
with torch.no_grad():
    imgs = torch.sigmoid(net2.decode(zg)).reshape(-1, 28, 28).numpy()
fig, ax = plt.subplots(figsize=(5.4, 5.4))
ax.imshow(gen.grid((255 * imgs).astype(np.uint8), 12), cmap="gray_r")
ax.set_axis_off()
ax.set_title("Decoded means on a 12 x 12 grid of the prior's quantiles")
labplot.save(fig, "lab01_manifold")

# samples from the prior, and interpolations, of the 16-dimensional VAE
gen.seed(30)
with torch.no_grad():
    smp = torch.sigmoid(net16.decode(torch.randn(40, 16))).reshape(-1, 28, 28).numpy()
pairs = [(0, 1), (2, 3), (4, 5), (6, 7)]
idx = {c: int(np.flatnonzero(yte == c)[0]) for c in range(10)}
rows = [V.interpolate(net16, XT[idx[a]], XT[idx[b]], n=10).reshape(-1, 28, 28).numpy() for a, b in
        [(0, 3), (5, 7), (1, 8), (2, 9)]]
fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.4), gridspec_kw=dict(width_ratios=[1, 1.25]))
ax[0].imshow(gen.grid((255 * smp).astype(np.uint8), 5), cmap="gray_r")
ax[0].set_title("40 samples: decoder means at z ~ N(0, I)")
ax[1].imshow(gen.grid((255 * np.concatenate(rows)).astype(np.uint8), 4), cmap="gray_r")
ax[1].set_title("Interpolations between two test images")
for a in ax:
    a.set_axis_off()
labplot.save(fig, "lab01_samples")

# beta: the balance of the two terms
rows = []
for beta in (0.25, 1.0, 4.0):
    _, _, rec, kl, _ = fit(16, 5, beta=beta, seed=40)
    rows.append((beta, rec, kl))
    print("beta = %.2f (5 epochs): test rec %.1f, KL %.1f nats" % (beta, rec, kl))
fig, ax = plt.subplots(figsize=(5.0, 3.2))
ax.plot([r[2] for r in rows], [r[1] for r in rows], marker="o", color=labplot.PALETTE[0])
for b, rec, kl in rows:
    ax.annotate("beta = %g" % b, (kl, rec), textcoords="offset points", xytext=(6, 4))
ax.set(xlabel="KL term (nats per image)", ylabel="reconstruction term (nats)", title="Rate against distortion")
labplot.save(fig, "lab01_beta")
