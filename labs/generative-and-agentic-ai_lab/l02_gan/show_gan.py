"""show_gan.py (Lab 2): three GANs on eight Gaussians in a ring (the saturating loss, the non-saturating loss, and
the Wasserstein critic with a gradient penalty), their snapshots and the modes they cover; then a small DCGAN on
Fashion-MNIST. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import gan as G  # noqa: E402

gen.seed(2)
gen.threads()
labplot.setup()
STEPS = 3000
g = torch.Generator().manual_seed(2)
real, centres = G.ring(20000, g)
runs = {}
for kind, ncrit, lr in (("saturating", 1, 2e-4), ("nonsat", 1, 2e-4), ("wgan-gp", 5, 1e-4)):
    gen.seed(20)
    Gn, Dn = G.MLP(2, 2), G.MLP(2, 1)
    with gen.Timer() as tm:
        hist, snaps = G.train_gan(Gn, Dn, real, 2, STEPS, kind, lr=lr, n_critic=ncrit,
                                  gen=torch.Generator().manual_seed(21), snap_every=500)
    runs[kind] = (hist, snaps)
    line = ", ".join("step %d: %d modes, %.0f%% near" % ((s,) + tuple(
        (lambda h, q: (h, 100 * q))(*G.mode_coverage(snaps[s], centres, 0.3)))) for s in (500, 1500, 3000))
    print("%-10s %s (%.0f s)" % (kind, line, tm.seconds))

names = {"saturating": "saturating loss", "nonsat": "non-saturating loss", "wgan-gp": "WGAN-GP"}
fig, ax = plt.subplots(3, 4, figsize=(9.6, 7.4), sharex=True, sharey=True)
for i, kind in enumerate(runs):
    for j, s in enumerate((500, 1000, 2000, 3000)):
        a = ax[i, j]
        a.scatter(real[:2000, 0], real[:2000, 1], s=2, color="#BBBBBB", marker="o")
        a.scatter(*runs[kind][1][s].T, s=2, color=labplot.PALETTE[i], marker="x")
        hit, share = G.mode_coverage(runs[kind][1][s], centres, 0.3)
        a.set_title("%s, step %d\n%d of 8 modes" % (names[kind], s, hit), fontsize=8)
        a.set_xlim(-3, 3)
        a.set_ylim(-3, 3)
        a.set_aspect("equal")
labplot.save(fig, "lab02_ring")

fig, ax = plt.subplots(1, 2, figsize=(8.6, 3.0))
for i, kind in enumerate(runs):
    h = np.array(runs[kind][0])
    w = 50
    sm = np.convolve(h[:, 1], np.ones(w) / w, mode="valid")
    (ax[1] if kind == "wgan-gp" else ax[0]).plot(np.arange(w, STEPS + 1), sm, color=labplot.PALETTE[i],
                                                 ls=labplot.LINES[i], label=names[kind] + " (G)")
ax[0].set(xlabel="step", ylabel="generator loss", title="Losses of the two classic GANs")
ax[1].set(xlabel="step", ylabel="-mean critic(fake)", title="WGAN-GP: the generator's loss")
for a in ax:
    a.legend()
labplot.save(fig, "lab02_losses")

# a discriminator that is ahead: trained alone for 500 steps against the untrained generator, then the game
for kind in ("saturating", "nonsat"):
    gen.seed(24)
    Gn, Dn = G.MLP(2, 2), G.MLP(2, 1)
    gd = torch.Generator().manual_seed(25)
    od = torch.optim.Adam(Dn.parameters(), lr=1e-3, betas=(0.5, 0.999))
    for _ in range(500):
        xr = real[torch.randint(len(real), (256,), generator=gd)]
        with torch.no_grad():
            xf = Gn(torch.randn(256, 2, generator=gd))
        ld = G.d_loss(Dn(xr), Dn(xf))
        od.zero_grad()
        ld.backward()
        od.step()
    with torch.no_grad():
        p_fake = torch.sigmoid(Dn(Gn(torch.randn(2000, 2, generator=gd)))).mean().item()
    _, snaps = G.train_gan(Gn, Dn, real, 2, 3000, kind, gen=torch.Generator().manual_seed(26), snap_every=500)
    line = ", ".join("step %d: %d modes, %.0f%% near" % ((s,) + tuple(
        (lambda h, q: (h, 100 * q))(*G.mode_coverage(snaps[s], centres, 0.3)))) for s in (500, 1500, 3000))
    print("D ahead (mean D(fake) %.4f), %-10s %s" % (p_fake, kind, line))

# a small DCGAN on Fashion-MNIST
x, _ = gen.fashion("train")
X = gen.to_unit(x)
gen.seed(22)
Gc, Dc = G.DCGenerator(), G.DCDiscriminator()
gg = torch.Generator().manual_seed(23)
z_fix = torch.randn(48, 64, generator=gg)
with gen.Timer() as tm:
    hist, _ = G.train_gan(Gc, Dc, X, 64, 1500, "nonsat", batch=64, lr=2e-4, gen=gg)
Gc.eval()
with torch.no_grad():
    imgs = gen.from_unit(Gc(z_fix))
    many = gen.from_unit(torch.cat([Gc(torch.randn(500, 64, generator=gg)) for _ in range(4)]))
clf = gen.load_classifier()
ref = gen.features(gen.fashion("test")[0], clf)
with torch.no_grad():
    pred = clf(gen.to_unit(many)).argmax(1).numpy()
print("DCGAN, 1,500 steps of 64 images (%.0f s): FD %.1f against the test images; classes of 2,000 samples: %s"
      % (tm.seconds, gen.fd(many, ref, clf), " ".join("%d" % c for c in np.bincount(pred, minlength=10))))
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.imshow(gen.grid(imgs, 6), cmap="gray_r")
ax.set_axis_off()
ax.set_title("DCGAN after 1,500 steps: 48 samples")
labplot.save(fig, "lab02_dcgan")
