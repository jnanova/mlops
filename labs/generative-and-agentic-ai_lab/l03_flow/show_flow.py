"""show_flow.py (Lab 3): a RealNVP fitted to two moons, its exact log-likelihood against a single Gaussian, its
density and samples; then the measures of a generator tried on sets of images whose faults are known (noise, blur,
missing classes, copies of the training set) and on the course's own generator. Prints the numbers and saves the
charts in out/."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import flow as Fl  # noqa: E402

gen.seed(3)
gen.threads()
labplot.setup()

# ---------------------------------------------------------------- a flow on two moons
tr = torch.from_numpy(gen.toy2d("moons", 8000, seed=1))
te = torch.from_numpy(gen.toy2d("moons", 4000, seed=2))
gen.seed(30)
net = Fl.RealNVP(layers=8, hidden=64)
opt = torch.optim.Adam(net.parameters(), lr=2e-3)
g = torch.Generator().manual_seed(31)
curve = []
with gen.Timer() as tm:
    for step in range(1, 3001):
        xb = tr[torch.randint(len(tr), (512,), generator=g)]
        loss = -net.log_prob(xb).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step % 50 == 0:
            with torch.no_grad():
                curve.append((step, -net.log_prob(te).mean().item()))
with torch.no_grad():
    nll_tr, nll_te = -net.log_prob(tr).mean().item(), -net.log_prob(te).mean().item()
mu, cov = tr.mean(0), torch.cov(tr.T)
gauss = torch.distributions.MultivariateNormal(mu, cov)
print("RealNVP, 8 coupling layers, %d parameters, 3,000 steps (%.0f s)" % (sum(p.numel() for p in net.parameters()),
                                                                         tm.seconds))
print("  negative log-likelihood (nats per point): training %.3f, test %.3f; one Gaussian fitted: test %.3f"
      % (nll_tr, nll_te, -gauss.log_prob(te).mean().item()))
fig, ax = plt.subplots(1, 3, figsize=(10.2, 3.3))
ax[0].scatter(*te[:2000].T, s=2, color=labplot.PALETTE[0])
ax[0].set_title("Test points")
gx, gy = torch.meshgrid(torch.linspace(-3, 3, 200), torch.linspace(-2.5, 2.5, 170), indexing="xy")
with torch.no_grad():
    dens = net.log_prob(torch.stack([gx.reshape(-1), gy.reshape(-1)], 1)).exp().reshape(gx.shape)
ax[1].imshow(dens.numpy(), origin="lower", extent=(-3, 3, -2.5, 2.5), cmap="viridis", aspect="auto")
ax[1].set_title("Density of the flow")
smp = net.sample(2000, torch.Generator().manual_seed(32))
ax[2].scatter(*smp.T, s=2, color=labplot.PALETTE[1], marker="x")
ax[2].set_title("2,000 samples of the flow")
for a in ax:
    a.set_xlim(-3, 3)
    a.set_ylim(-2.5, 2.5)
labplot.save(fig, "lab03_moons")
fig, ax = plt.subplots(figsize=(5.0, 3.0))
ax.plot(*zip(*curve), color=labplot.PALETTE[0])
ax.axhline(-gauss.log_prob(te).mean().item(), color=labplot.PALETTE[3], ls="--", label="one Gaussian")
ax.set(xlabel="step", ylabel="test NLL (nats per point)", title="Exact likelihood while training")
ax.legend()
labplot.save(fig, "lab03_nll")

# the flow as a sequence of maps: where a grid of latent points lands after each pair of layers
zs = torch.randn(3000, 2, generator=torch.Generator().manual_seed(33))
stages = [zs.numpy()]
with torch.no_grad():
    x = zs
    for i, layer in enumerate(reversed(net.layers)):
        x = layer.inverse(x)
        if i % 2 == 1:
            stages.append(x.numpy().copy())
fig, ax = plt.subplots(1, len(stages), figsize=(11, 2.4), sharex=True, sharey=True)
for i, s in enumerate(stages):
    ax[i].scatter(s[:, 0], s[:, 1], s=1, c=zs[:, 0].numpy(), cmap="coolwarm")
    ax[i].set_title("z" if i == 0 else "after %d layers" % (2 * i), fontsize=9)
    ax[i].set_xlim(-3.5, 3.5)
    ax[i].set_ylim(-3.5, 3.5)
labplot.save(fig, "lab03_stages")

# ---------------------------------------------------------------- measuring generators of images
clf = gen.load_classifier()
xtr, ytr = gen.fashion("train")
xte, yte = gen.fashion("test")
ref = gen.features(xte, clf)
rng = gen.rng(34)
N = 2000


def noisy(x, sd):
    return np.clip(x.astype(np.float32) + rng.normal(0, sd * 255, size=x.shape), 0, 255).astype(np.uint8)


def blur(x):
    t = torch.from_numpy(x.astype(np.float32)).unsqueeze(1)
    k = torch.ones(1, 1, 3, 3) / 9
    return torch.nn.functional.conv2d(t, k, padding=1)[:, 0].round().clamp(0, 255).byte().numpy()


def course_samples(n, seed):
    """n images of the course's flow model (Unit 2): 20 Euler steps from noise, each with a random class."""
    flow = gen.load_flow()
    gg = torch.Generator().manual_seed(seed)
    y = torch.randint(10, (n,), generator=gg)
    x = torch.randn(n, 1, 28, 28, generator=gg)
    ts = torch.linspace(1, 0, 21)
    with torch.no_grad():
        for i in range(20):
            x = x + (ts[i + 1] - ts[i]) * flow(x, ts[i].repeat(n), y)
    return gen.from_unit(x)


sets = {
    "training images": xtr[rng.permutation(len(xtr))[:N]],
    "noise, sd 0.1": noisy(xtr[:N], 0.1),
    "noise, sd 0.3": noisy(xtr[:N], 0.3),
    "blurred": blur(xtr[:N]),
    "five classes only": xtr[ytr < 5][:N],
    "copies of 50 images": np.repeat(xtr[:50], N // 50, axis=0),
}
with gen.Timer() as tm:
    sets["course generator"] = course_samples(N, 35)
print("2,000 images of the course's generator in %.0f s" % tm.seconds)
ref_sub = ref[rng.permutation(len(ref))[:N]]
rows = []
for name, imgs in sets.items():
    f = gen.features(imgs, clf)
    fd = Fl.frechet(f, ref)
    p, r = Fl.precision_recall(ref_sub, f, k=3)
    rows.append((name, fd, p, r))
    print("  %-22s FD %7.1f   precision %.2f   recall %.2f" % (name, fd, p, r))
fig, ax = plt.subplots(1, 2, figsize=(9.4, 3.4))
names = [r[0] for r in rows]
ax[0].barh(names, [r[1] for r in rows], color=labplot.PALETTE[0])
ax[0].set(xscale="log", xlabel="FD to the test images (log scale)", title="Frechet distance")
ax[0].invert_yaxis()
for i, (n, fd, p, r) in enumerate(rows):
    ax[1].scatter(r, p, color=labplot.PALETTE[i % 8], marker="osD^v<>"[i % 7], s=40, label=n)
ax[1].set(xlabel="recall", ylabel="precision", xlim=(-0.05, 1.05), ylim=(-0.05, 1.05),
          title="Precision and recall (k = 3)")
ax[1].legend(fontsize=7, loc="lower left")
labplot.save(fig, "lab03_measures")

# ---------------------------------------------------------------- memorisation
flat = lambda a: a.reshape(len(a), -1).astype(np.float32) / 255  # noqa: E731
pool = flat(xtr)
d_test = Fl.nearest_distance(flat(xte[:1000]), pool)
d_gen = Fl.nearest_distance(flat(sets["course generator"][:1000]), pool)
d_copy = Fl.nearest_distance(flat(sets["copies of 50 images"][:1000]), pool)
print("distance to the nearest training image (pixels in [0, 1]), median: test images %.2f, course generator %.2f,"
      " copies %.2f; generated images closer than the closest 1%% of test images: %.1f%%"
      % (np.median(d_test), np.median(d_gen), np.median(d_copy), 100 * (d_gen < np.quantile(d_test, 0.01)).mean()))
fig, ax = plt.subplots(figsize=(5.6, 3.2))
bins = np.linspace(0, max(d_test.max(), d_gen.max()), 40)
ax.hist(d_test, bins=bins, alpha=0.6, color=labplot.PALETTE[0], label="test images", hatch="//")
ax.hist(d_gen, bins=bins, alpha=0.6, color=labplot.PALETTE[1], label="course generator")
ax.set(xlabel="distance to the nearest of 60,000 training images", ylabel="images",
       title="Is the generator copying its training set?")
ax.legend()
labplot.save(fig, "lab03_memorise")
order = np.argsort(d_gen)[:8]
idx = [int(np.argmin(((pool - flat(sets["course generator"][i:i + 1])) ** 2).sum(1))) for i in order]
pairs = np.concatenate([sets["course generator"][order], xtr[idx]])
fig, ax = plt.subplots(figsize=(6.4, 1.9))
ax.imshow(gen.grid(pairs, 2), cmap="gray_r")
ax.set_axis_off()
ax.set_title("Top: the 8 generated images closest to a training image; bottom: that training image")
labplot.save(fig, "lab03_neighbours")
