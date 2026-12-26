"""show_lfa.py (Lab 10): Sutton and Barto's Figure 9.1 (gradient MC with state aggregation on the 1,000-state
walk) with semi-gradient TD beside it; semi-gradient SARSA with tile coding on MountainCar-v0 (Figures 10.1 and 10.2);
Baird's counterexample with semi-gradient TD and with TDC (Figures 11.2 and 11.5)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import lfa  # noqa: E402

labplot.setup()
print("(a) The 1,000-state walk, 10 groups of 100 states, 100,000 episodes")
true = lfa.walk_true_values()
with rl.Timer() as t:
    eps = lfa.walk_episodes(100_000, seed=0)
    w_mc = lfa.gradient_mc(eps, 10, 2e-5)
    w_td = lfa.semi_td(eps, 10, 2e-4)
visits = np.zeros(1000)
for states, _ in eps:
    np.add.at(visits, states - 1, 1)
mu = visits / visits.sum()
group_true = true.reshape(10, 100).mean(axis=1)
print("  group:                 " + " ".join("%6d" % (g + 1) for g in range(10)))
print("  true (group average):  " + " ".join("%+.3f" % x for x in group_true))
print("  gradient MC, 2e-5:     " + " ".join("%+.3f" % x for x in w_mc))
print("  semi-gradient TD, 2e-4:" + " ".join("%+.3f" % x for x in w_td))
ve = lambda w: np.sum(mu * (np.repeat(w, 100) - true) ** 2)       # noqa: E731
print("  mean squared value error VE (weighted by mu): MC %.4f, TD %.4f  (%.0f s)" % (ve(w_mc), ve(w_td), t.seconds))
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.plot(np.arange(1, 1001), true, color="0.4", lw=2.5, alpha=0.6, label="true value")
ax.step(np.arange(1, 1001), np.repeat(w_mc, 100), where="mid", color=labplot.PALETTE[0], label="gradient MC")
ax.step(np.arange(1, 1001), np.repeat(w_td, 100), where="mid", color=labplot.PALETTE[3], ls="--",
        label="semi-gradient TD(0)")
ax.set(xlabel="state", ylabel="value", ylim=(-1, 1), title="State aggregation on the 1,000-state walk")
ax2 = ax.twinx()
ax2.fill_between(np.arange(1, 1001), mu, color="0.85", step="mid")
ax2.set(ylim=(0, 0.02), ylabel="distribution mu")
ax2.grid(False)
ax.set_zorder(ax2.get_zorder() + 1)
ax.patch.set_visible(False)
ax.legend(fontsize=8, loc="upper left")
labplot.save(fig, "lab10_walk")

print("\n(b) MountainCar-v0: semi-gradient SARSA, 8 tilings of 8 x 8 tiles, eps = 0; 10 runs of 500 episodes")
car = gym.make("MountainCar-v0", max_episode_steps=10_000)
coder = lfa.TileCoder([-1.2, -0.07], [0.6, 0.07])
fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
with rl.Timer() as t:
    for j, alpha in enumerate((0.1, 0.2, 0.5)):
        runs = [lfa.sarsa_mountain(car, 500, alpha, coder, seed=r) for r in range(10)]
        steps = np.mean([s for s, _ in runs], axis=0)
        print("  alpha = %.1f/8: steps in episode 1 %.0f, 10 %.0f, 50 %.0f, 100 %.0f, 500 %.0f; mean over 451-500 %.0f"
              % (alpha, steps[0], steps[9], steps[49], steps[99], steps[499], steps[450:].mean()))
        axes[0].semilogy(np.arange(1, 501), steps, label="alpha = %.1f/8" % alpha, color=labplot.PALETTE[j],
                         ls=labplot.LINES[j])
        if alpha == 0.5:
            W = runs[0][1]
print("  (%.0f s)" % t.seconds)
axes[0].set(xlabel="episode", ylabel="steps per episode (10 runs, log)", title="Mountain car: learning to climb")
axes[0].legend(fontsize=8)
pos = np.linspace(-1.2, 0.6, 60)
vel = np.linspace(-0.07, 0.07, 60)
cost = np.array([[-W[:, coder.indices([p, v])].sum(axis=1).max() for p in pos] for v in vel])
im = axes[1].imshow(cost, origin="lower", aspect="auto", cmap="Greys", extent=(-1.2, 0.6, -0.07, 0.07))
axes[1].set(xlabel="position", ylabel="velocity", title="Cost to go, -max_a q(s, a), after 500 episodes")
axes[1].grid(False)
fig.colorbar(im, ax=axes[1], label="steps to go (estimated)")
labplot.save(fig, "lab10_mountain")
print("  cost to go at the start (-0.5, 0): %.0f steps; near the top (0.4, 0.03): %.0f"
      % (-W[:, coder.indices([-0.5, 0.0])].sum(axis=1).max(), -W[:, coder.indices([0.4, 0.03])].sum(axis=1).max()))

print("\n(c) Baird's counterexample, 1,000 steps")
h_td = lfa.baird(1000, 0.01)
h_tdc = lfa.baird(1000, 0.005, beta=0.05)
print("  semi-gradient TD (alpha 0.01): weights after 1,000 steps " + " ".join("%.1f" % x for x in h_td[-1]))
print("  TDC (alpha 0.005, beta 0.05):  weights after 1,000 steps " + " ".join("%.2f" % x for x in h_tdc[-1]))
h_long = lfa.baird(20_000, 0.005, beta=0.05)
print("  TDC after 20,000 steps:         " + " ".join("%.2f" % x for x in h_long[-1])
      + "   (the values X w: %s)" % " ".join("%.2f" % x for x in lfa.X_BAIRD @ h_long[-1]))
X, mu7 = lfa.X_BAIRD, np.full(7, 1 / 7)               # the behaviour policy visits the 7 states equally
D = np.diag(mu7)
proj = X @ np.linalg.pinv(X.T @ D @ X) @ X.T @ D       # projection onto the representable values, in mu's norm


def errors(w):
    v = X @ w
    be = 0.99 * v[6] - v                               # the target policy always goes to state 7; rewards are 0
    pbe = proj @ be
    return np.sqrt(mu7 @ v ** 2), np.sqrt(mu7 @ pbe ** 2)


for name, h in (("semi-gradient TD, 1,000 steps", h_td), ("TDC, 1,000 steps", h_tdc), ("TDC, 20,000 steps", h_long)):
    ve, pbe = errors(h[-1])
    print("  %-30s root VE %.3f, root PBE %.4f" % (name, ve, pbe))
print("  (the true values are all 0: TDC keeps the weights bounded and drives the projected Bellman error down, "
      "but the error left in the values barely changes it, so the values move towards 0 very slowly)")
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
for ax, h, title in ((axes[0], h_td, "Semi-gradient off-policy TD"), (axes[1], h_tdc, "TDC")):
    for k in range(8):
        ax.plot(h[:, k], lw=1, color=labplot.PALETTE[k % 8] if k < 7 else "0.3", ls=labplot.LINES[k % 8],
                label="w%d" % (k + 1))
    ax.set(xlabel="step", ylabel="weight", title=title)
axes[0].legend(fontsize=7, ncol=4)
labplot.save(fig, "lab10_baird")
