"""show_samplers.py (Lab 5): the course's flow model sampled with Euler and Heun steps of the probability-flow ODE
and with the stochastic DDPM-style sampler, for 1 to 32 steps, measured by the Frechet distance (FD) in the
features of the course's classifier; the clean-image predictions along one path; and a shifted grid of times.
Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import samplers as S  # noqa: E402

gen.seed(5)
gen.threads()
labplot.setup()
net = S.count_nfe(gen.load_flow())
clf = gen.load_classifier()
xte, _ = gen.fashion("test")
ref = gen.features(xte, clf)
N = 500
g = torch.Generator().manual_seed(50)
noise = torch.randn(N, 1, 28, 28, generator=g)
y = torch.randint(10, (N,), generator=g)

ftest = gen.frechet(gen.features(xte[:N], clf), ref)
print("FD of %d test images against all 10,000 (the floor at this sample size): %.1f" % (N, ftest))
res = {"Euler": [], "Heun": [], "stochastic (eta = 1)": []}
for steps in (1, 2, 4, 8, 16, 32):
    for name in res:
        if name == "Heun" and steps == 1:
            continue
        net.images = 0
        ts = S.time_grid(steps)
        with gen.Timer() as tm:
            if name == "Euler":
                x = S.euler(net, noise, y, ts)
            elif name == "Heun":
                x = S.heun(net, noise, y, ts)
            else:
                x = S.stochastic(net, noise, y, ts, 1.0, torch.Generator().manual_seed(51))
        nfe = net.images / N
        fd = gen.fd(gen.from_unit(x), ref, clf)
        res[name].append((steps, nfe, fd, tm.seconds))
for name, rows in res.items():
    print("%-21s " % name + "  ".join("%d steps (NFE %d): FD %.1f" % (s, n, f) for s, n, f, _ in rows))
print("time for one evaluation of the network on one image: %.2f ms" % (
    1000 * sum(r[3] for r in res["Euler"]) / sum(r[1] for r in res["Euler"]) / N))
ts = S.time_grid(8, shift=3.0)
x = S.euler(net, noise, y, ts)
print("Euler, 8 steps on the grid shifted by 3 (times %s): FD %.1f" % (
    ", ".join("%.2f" % t for t in ts.tolist()), gen.fd(gen.from_unit(x), ref, clf)))

fig, ax = plt.subplots(figsize=(6.0, 3.6))
for j, (name, rows) in enumerate(res.items()):
    ax.plot([r[1] for r in rows], [r[2] for r in rows], marker="osD"[j], color=labplot.PALETTE[j],
            ls=labplot.LINES[j], label=name)
ax.axhline(ftest, color="#777777", ls=":", label="test images (floor)")
ax.set(xscale="log", yscale="log", xlabel="network evaluations per image (NFE)", ylabel="FD (500 images)",
       title="Quality against the cost of sampling")
ax.legend()
labplot.save(fig, "lab05_fd_nfe")

rows = []
for name in res:
    ts = S.time_grid(8)
    if name == "Euler":
        x = S.euler(net, noise[:12], y[:12], ts)
    elif name == "Heun":
        x = S.heun(net, noise[:12], y[:12], ts)
    else:
        x = S.stochastic(net, noise[:12], y[:12], ts, 1.0, torch.Generator().manual_seed(51))
    rows.append(gen.from_unit(x))
for steps in (1, 32):
    rows.append(gen.from_unit(S.euler(net, noise[:12], y[:12], S.time_grid(steps))))
fig, ax = plt.subplots(figsize=(7.4, 3.6))
ax.imshow(gen.grid(np.concatenate(rows), 5), cmap="gray_r")
ax.set_axis_off()
ax.set_title("Same noise, same classes. Rows: Euler 8, Heun 8, stochastic 8, Euler 1, Euler 32 steps")
labplot.save(fig, "lab05_grids")

# one path: x_t and the clean-image prediction x0_hat at each of 10 Euler steps
ts = S.time_grid(10)
x = noise[3:4].clone()
top, bottom = [], []
with torch.no_grad():
    for t, tn in zip(ts[:-1], ts[1:]):
        v = net(x, torch.full((1,), float(t)), y[3:4])
        x0, _ = S.predictions(v, x, float(t))
        top.append(gen.from_unit(x)[0])
        bottom.append(gen.from_unit(x0)[0])
        x = x + (tn - t) * v
top.append(gen.from_unit(x)[0])
bottom.append(gen.from_unit(x)[0])
fig, ax = plt.subplots(figsize=(8.4, 2.0))
ax.imshow(gen.grid(np.stack(top + bottom), 2), cmap="gray_r")
ax.set_axis_off()
ax.set_title("Top: x_t at t = 1.0, 0.9, ..., 0. Bottom: the prediction x0_hat made at that point")
labplot.save(fig, "lab05_path")
