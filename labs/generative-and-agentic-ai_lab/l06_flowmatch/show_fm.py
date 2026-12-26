"""show_fm.py (Lab 6): flow matching from a Gaussian to eight Gaussians in a ring, with three couplings: independent
pairs, pairs by minibatch optimal transport, and reflow (the pairs of the first model). The paths, their
straightness, and the quality of samples made in 1 to 32 Euler steps (energy distance to fresh data). Prints the
numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import fm as F  # noqa: E402

gen.seed(6)
gen.threads()
labplot.setup()
data = torch.from_numpy(gen.toy2d("gauss8", 50000, seed=60))
test = torch.from_numpy(gen.toy2d("gauss8", 4000, seed=61))


def indep(b, g):
    return data[torch.randint(len(data), (b,), generator=g)], torch.randn(b, 2, generator=g)


def ot(b, g):
    x0, x1 = indep(b, g)
    return x0, F.ot_pairs(x0, x1)


models = {}
for name, sampler, seed in (("independent", indep, 62), ("minibatch OT", ot, 63)):
    gen.seed(seed)
    net = F.FieldMLP(2)
    with gen.Timer() as tm:
        losses = F.train(net, sampler, 3000, gen=torch.Generator().manual_seed(seed))
    models[name] = net
    print("%-13s 3,000 steps (%.0f s), loss %.3f (mean of the last 200)" % (name, tm.seconds, np.mean(losses[-200:])))
r0, r1 = F.reflow_pairs(models["independent"], 50000, steps=100, gen=torch.Generator().manual_seed(64))


def reflow(b, g):
    i = torch.randint(len(r0), (b,), generator=g)
    return r0[i], r1[i]


gen.seed(65)
net = F.FieldMLP(2)
with gen.Timer() as tm:
    losses = F.train(net, reflow, 3000, gen=torch.Generator().manual_seed(65))
models["reflow"] = net
print("%-13s 3,000 steps on 50,000 pairs of the independent model (%.0f s), loss %.3f" % (
    "reflow", tm.seconds, np.mean(losses[-200:])))

z = torch.randn(4000, 2, generator=torch.Generator().manual_seed(66))
print("energy distance of fresh data to the test set: %.4f" % F.energy_distance(
    torch.from_numpy(gen.toy2d("gauss8", 4000, seed=67)), test))
quality = {}
for name, net in models.items():
    quality[name] = [(k, F.energy_distance(F.integrate(net, z, k), test)) for k in (1, 2, 4, 8, 32)]
    st = F.straightness(F.integrate(net, z[:1000], 32, keep=True))
    print("%-13s straightness %.3f; energy distance at 1, 2, 4, 8, 32 steps: %s" % (
        name, st, ", ".join("%.4f" % q for _, q in quality[name])))

fig, ax = plt.subplots(1, 3, figsize=(10.8, 3.6), sharex=True, sharey=True)
for a, (name, net) in zip(ax, models.items()):
    path = F.integrate(net, z[:150], 32, keep=True).numpy()
    for i in range(150):
        a.plot(path[:, i, 0], path[:, i, 1], lw=0.5, color=labplot.PALETTE[0], alpha=0.6)
    a.scatter(path[0, :, 0], path[0, :, 1], s=4, color="#999999", marker="o", label="noise (t = 1)")
    a.scatter(path[-1, :, 0], path[-1, :, 1], s=6, color=labplot.PALETTE[3], marker="x", label="sample (t = 0)")
    a.set_title("%s: straightness %.3f" % (name, F.straightness(F.integrate(net, z[:1000], 32, keep=True))),
                fontsize=9)
    a.set_aspect("equal")
ax[0].legend(fontsize=7, loc="lower left")
labplot.save(fig, "lab06_paths")

fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.4))
for j, (name, rows) in enumerate(quality.items()):
    ax[0].plot([k for k, _ in rows], [q for _, q in rows], marker="os^"[j], color=labplot.PALETTE[j],
               ls=labplot.LINES[j], label=name)
ax[0].set(xscale="log", yscale="log", xlabel="Euler steps", ylabel="energy distance to test data",
          title="Fewer steps: who keeps the quality?")
ax[0].legend()
for j, (name, net) in enumerate(models.items()):
    one = F.integrate(net, z[:1500], 1).numpy()
    ax[1].scatter(one[:, 0], one[:, 1], s=3, color=labplot.PALETTE[j], marker="o^s"[j], label=name, alpha=0.6)
ax[1].set(title="Samples made in ONE step", xlim=(-3.5, 3.5), ylim=(-3.5, 3.5))
ax[1].set_aspect("equal")
ax[1].legend(fontsize=7, markerscale=2)
labplot.save(fig, "lab06_steps")
