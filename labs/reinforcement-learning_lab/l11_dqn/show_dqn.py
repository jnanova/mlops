"""show_dqn.py (Lab 11): DQN on CartPole-v1 with five seeds (learning curves; the greedy policies' returns summarised
by the interquartile mean with a bootstrap interval; how the learnt values compare with the returns), then DQN against
Double DQN when the rewards the learner sees are noisy, three seeds each. No return of CartPole can exceed
1 / (1 - 0.99) = 100. Eleven runs of 40,000 steps: 12 to 13 minutes on one CPU thread."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import dqn  # noqa: E402

labplot.setup()
rl.threads()
print(rl.show_device())


def run(name, seed, **kw):
    with rl.Timer() as t:
        out = dqn.train(seed, steps=40_000, **kw)
    out["eval"] = dqn.greedy_returns(out["net"])
    out["gap"] = dqn.value_gap(out["net"])
    print("  %-22s seed %d: %3d episodes; last 10 episodes %5.1f; greedy policy over 20 episodes %5.1f (min %3.0f); "
          "largest Q seen %5.1f; Q minus the actual return %+6.1f  (%.0f s)"
          % (name, seed, len(out["returns"]), np.mean(out["returns"][-10:]), np.mean(out["eval"]),
             np.min(out["eval"]), max(out["max_q"]), out["gap"], t.seconds))
    return out


print("(a) DQN, five seeds")
plain = [run("DQN", s) for s in range(5)]
scores = np.array([np.mean(o["eval"]) for o in plain])
m, lo, hi = rl.bootstrap_ci(scores, stat=rl.iqm, n=2000, seed=0)
mm, mlo, mhi = rl.bootstrap_ci(scores, stat=np.mean, n=2000, seed=0)
print("  scores (each the mean of 20 greedy episodes): %s" % " ".join("%.1f" % x for x in scores))
print("  IQM %.1f (95%% bootstrap interval over seeds %.1f to %.1f); mean %.1f (%.1f to %.1f); median %.1f"
      % (m, lo, hi, mm, mlo, mhi, np.median(scores)))
print("  largest Q seen in training, per seed: %s (no return can exceed 100)"
      % " ".join("%.1f" % max(o["max_q"]) for o in plain))

print("\n(b) Noisy rewards: the learner sees r + N(0, 1); DQN against Double DQN, three seeds each")
noisy = {"DQN": [run("DQN, noisy rewards", s, reward_noise=1.0) for s in range(3)],
         "Double DQN": [run("Double DQN, noisy rewards", s, double=True, reward_noise=1.0) for s in range(3)]}
for name, runs in noisy.items():
    print("  %-10s mean of the three: greedy return %.1f; Q minus actual return %+.1f; largest Q seen %.1f"
          % (name, np.mean([np.mean(o["eval"]) for o in runs]), np.mean([o["gap"] for o in runs]),
             np.mean([max(o["max_q"]) for o in runs])))

fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
for j, o in enumerate(plain):
    axes[0].plot(o["ends"], rl.smooth(np.array(o["returns"]), 10), lw=1, color=labplot.PALETTE[j],
                 ls=labplot.LINES[j], label="seed %d" % j)
axes[0].set(xlabel="environment step", ylabel="episode return (smoothed over 10)", title="DQN, five seeds",
            ylim=(0, 520))
axes[0].legend(fontsize=7)
for j, s in enumerate(scores):
    axes[1].scatter([s], [j], color=labplot.PALETTE[j], marker="o", zorder=3)
axes[1].errorbar([m], [5.5], xerr=[[m - lo], [hi - m]], fmt="s", color="k", capsize=5)
axes[1].errorbar([mm], [6.5], xerr=[[mm - mlo], [mhi - mm]], fmt="D", color="0.4", capsize=5)
axes[1].set(xlim=(440, 505), ylim=(-0.7, 7.2), yticks=[0, 1, 2, 3, 4, 5.5, 6.5],
            yticklabels=["seed %d" % j for j in range(5)] + ["IQM, 95% interval", "mean, 95% interval"],
            xlabel="greedy return (mean of 20 episodes)", title="Each seed, and two summaries")
x = np.arange(1, 41) * 1000
for j, (name, runs) in enumerate(noisy.items()):
    for k, o in enumerate(runs):
        axes[2].plot(x, o["max_q"], color=labplot.PALETTE[j], ls=labplot.LINES[j], lw=1,
                     label=name if k == 0 else None)
axes[2].axhline(100, color="0.3", lw=1.5, ls=":", label="100: no return is larger")
axes[2].set(xlabel="environment step", ylabel="largest Q in each 1,000 steps' batches",
            title="Noisy rewards: overestimation", ylim=(0, None))
axes[2].legend(fontsize=7)
labplot.save(fig, "lab11_dqn")
