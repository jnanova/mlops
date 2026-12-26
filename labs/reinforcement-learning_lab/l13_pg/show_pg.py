"""show_pg.py (Lab 13): REINFORCE without and with a learnt baseline (three seeds, 600 episodes), the variance of the
gradient estimate with and without the baseline at three stages of learning, and one-step actor-critic (two seeds,
250 episodes). About four and a half minutes on one CPU thread."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import pg  # noqa: E402

labplot.setup()
rl.threads()
print(rl.show_device())
fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
print("(a) REINFORCE, gamma = 0.99, Adam 1e-3, one update per episode; three seeds, 600 episodes")
curves = {}
with rl.Timer() as t:
    for j, base in enumerate((False, True)):
        name = "REINFORCE with a baseline" if base else "REINFORCE"
        runs = [pg.reinforce(600, baseline=base, seed=s) for s in range(3)]
        R = np.array([r for r, _, _ in runs])
        curves[name] = R
        print("  %-26s mean return, episodes 1-100 %.1f, 201-300 %.1f, 501-600 %.1f; per seed (501-600): %s"
              % (name, R[:, :100].mean(), R[:, 200:300].mean(), R[:, 500:].mean(),
                 " ".join("%.0f" % x for x in R[:, 500:].mean(axis=1))))
        axes[0].plot(np.arange(1, 601), rl.smooth(R.mean(axis=0), 20), label=name, color=labplot.PALETTE[j],
                     ls=labplot.LINES[j])
print("  (%.0f s)" % t.seconds)

print("\n(b) The variance of one episode's gradient estimate, 100 episodes at each stage (seed 0 with a baseline)")
stages = (25, 100, 300)
ratios = []
with rl.Timer() as t:
    for n in stages:
        _, pnet, vnet = pg.reinforce(n, baseline=True, seed=0)
        plain, based = pg.gradient_samples(pnet, vnet, 100, seed=900_000)
        vp, vb = plain.var(axis=0).sum(), based.var(axis=0).sum()
        mp, mb = np.linalg.norm(plain.mean(axis=0)), np.linalg.norm(based.mean(axis=0))
        ratios.append(vp / vb)
        print("  after %3d episodes: total variance without the baseline %.3g, with it %.3g (%.1f times smaller); "
              "length of the mean gradient %.3g and %.3g" % (n, vp, vb, vp / vb, mp, mb))
print("  (%.0f s)" % t.seconds)
axes[1].bar(range(3), ratios, color="0.45")
axes[1].set(xticks=range(3), xticklabels=["%d" % n for n in stages], xlabel="episodes of training so far",
            ylabel="variance without / with", title="How much the baseline cuts the variance")
for k, r in enumerate(ratios):
    axes[1].text(k, r, "%.1f x" % r, ha="center", va="bottom", fontsize=9)

print("\n(c) One-step actor-critic (an update after every step); two seeds, 250 episodes")
with rl.Timer() as t:
    ac = np.array([pg.actor_critic(250, seed=s)[0] for s in range(2)])
print("  mean return, episodes 1-50 %.1f, 101-150 %.1f, 201-250 %.1f; per seed (201-250): %s  (%.0f s)"
      % (ac[:, :50].mean(), ac[:, 100:150].mean(), ac[:, 200:].mean(),
         " ".join("%.0f" % x for x in ac[:, 200:].mean(axis=1)), t.seconds))
steps_r = [np.cumsum(r) for r in curves["REINFORCE with a baseline"]]
steps_a = [np.cumsum(r) for r in ac]
for k in range(len(steps_r)):
    axes[2].plot(steps_r[k], rl.smooth(curves["REINFORCE with a baseline"][k], 20), color=labplot.PALETTE[1],
                 ls=labplot.LINES[1], lw=1, label="REINFORCE with a baseline" if k == 0 else None)
for k in range(len(steps_a)):
    sm = rl.smooth(ac[k], 20)
    axes[2].plot(steps_a[k], sm, color=labplot.PALETTE[2 + 2 * k], ls=labplot.LINES[2 + k], lw=1.6,
                 label="one-step actor-critic, seed %d" % k)
    axes[2].plot(steps_a[k][-1], sm[-1], marker="o", color=labplot.PALETTE[2 + 2 * k])
axes[0].set(xlabel="episode", ylabel="return (3 seeds, smoothed over 20)", title="REINFORCE", ylim=(0, 520))
axes[0].legend(fontsize=8)
axes[2].set(xlabel="environment steps", ylabel="return (smoothed over 20)", title="Per step of experience",
            ylim=(0, 520), xlim=(0, 120_000))
axes[2].legend(fontsize=8)
labplot.save(fig, "lab13_pg")
