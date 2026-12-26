"""show_control.py (Lab 8): SARSA, Q-learning and expected SARSA on the cliff (Sutton and Barto, Example 6.6 and
Figure 6.3); the paths their greedy policies take; maximisation bias and double Q-learning (Figure 6.5); Taxi-v4,
against the optimal policy found by value iteration on Taxi's own model."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import envs  # noqa: E402
import labplot  # noqa: E402
import rl  # noqa: E402
import control as C  # noqa: E402

labplot.setup()
NAMES = {"sarsa": "SARSA", "q": "Q-learning", "expected": "expected SARSA"}
cliff = gym.make("CliffWalking-v1")
print("(a) The cliff: alpha = 0.5, eps = 0.1, 500 episodes, 50 runs")
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
learnt = {}
with rl.Timer() as t:
    for j, m in enumerate(NAMES):
        sums = np.array([C.learn(cliff, m, 500, 0.5, 0.1, seed=r)[1] for r in range(50)])
        learnt[m] = C.learn(cliff, m, 500, 0.5, 0.1, seed=0)[0]
        print("  %-15s sum of rewards per episode, episodes 401-500: %.1f (runs from %.1f to %.1f)"
              % (NAMES[m], sums[:, 400:].mean(), sums[:, 400:].mean(axis=1).min(), sums[:, 400:].mean(axis=1).max()))
        axes[0].plot(np.arange(1, 501), rl.smooth(sums.mean(axis=0), 10), label=NAMES[m], color=labplot.PALETTE[j],
                     ls=labplot.LINES[j])
print("  (%.0f s)" % t.seconds)
axes[0].set(xlabel="episode", ylabel="sum of rewards in the episode", ylim=(-100, 0),
            title="Online performance (50 runs, smoothed over 10 episodes)")
axes[0].legend(fontsize=8)

print("\n(b) Interim performance: the average over the first 100 episodes, 20 runs, eps = 0.1")
alphas = np.round(np.arange(0.1, 1.01, 0.1), 1)
with rl.Timer() as t:
    for j, m in enumerate(NAMES):
        perf = [np.mean([C.learn(cliff, m, 100, a, 0.1, seed=100 + r)[1].mean() for r in range(20)]) for a in alphas]
        print("  %-15s " % NAMES[m] + " ".join("%.1f: %.0f" % (a, p) for a, p in zip(alphas, perf)))
        axes[1].plot(alphas, perf, marker="o", ms=4, label=NAMES[m], color=labplot.PALETTE[j], ls=labplot.LINES[j])
print("  (%.0f s)" % t.seconds)
axes[1].set(xlabel="alpha", ylabel="average sum of rewards, episodes 1-100", title="Step size and the cliff",
            ylim=(-160, 0))
axes[1].legend(fontsize=8)
labplot.save(fig, "lab08_cliff")

short = gym.make("CliffWalking-v1", max_episode_steps=100)
fig, axes = plt.subplots(1, 3, figsize=(12, 2.6))
DELTA = {0: (-1, 0), 1: (0, 1), 2: (1, 0), 3: (0, -1)}       # CliffWalking's actions: up, right, down, left
for ax, (m, Q) in zip(axes, learnt.items()):
    s, _ = short.reset(seed=0)
    path = [s]
    while True:
        s, r, term, trunc, _ = short.step(int(Q[s].argmax()))
        path.append(s)
        if term or trunc:
            break
    print("  %-15s greedy path: %d steps" % (NAMES[m], len(path) - 1))
    grid = np.zeros((4, 12))
    grid[3, 1:11] = 1
    ax.imshow(grid, cmap="Greys", vmin=0, vmax=1.6)
    rc = np.array([divmod(p, 12) for p in path])
    ax.plot(rc[:, 1], rc[:, 0], color="k", lw=2, marker="o", ms=3)
    ax.text(0, 3, "S", ha="center", va="center", fontweight="bold")
    ax.text(11, 3, "G", ha="center", va="center", fontweight="bold")
    ax.text(5.5, 3, "the cliff", ha="center", va="center", color="white", fontsize=9)
    ax.set(title="%s: %d steps" % (NAMES[m], len(path) - 1), xticks=[], yticks=[])
    ax.grid(False)
labplot.save(fig, "lab08_paths")

print("\n(c) Maximisation bias (Example 6.7): the share of episodes that go left from A, 10,000 runs, "
      "alpha = 0.1, eps = 0.1")
mb = C.MaxBias()
with rl.Timer() as t:
    L_q = np.mean([C.q_maxbias(mb, 300, 0.1, 0.1, r)[1] for r in range(10_000)], axis=0)
    L_d = np.mean([C.double_q(mb, 300, 0.1, 0.1, r)[1] for r in range(10_000)], axis=0)
for k in (1, 10, 20, 50, 100, 300):
    print("  episode %3d: Q-learning %.1f%%, double Q-learning %.1f%%" % (k, 100 * L_q[k - 1], 100 * L_d[k - 1]))
print("  (the optimal policy goes left only by exploring: eps/2 = 5%%; %.0f s)" % t.seconds)
fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(np.arange(1, 301), 100 * L_q, label="Q-learning", color=labplot.PALETTE[0], ls=labplot.LINES[0])
ax.plot(np.arange(1, 301), 100 * L_d, label="double Q-learning", color=labplot.PALETTE[1], ls=labplot.LINES[1])
ax.axhline(5, color="0.4", lw=2.5, alpha=0.5, label="optimal (5%, exploration only)")
ax.set(xlabel="episode", ylabel="% of runs going left from A", title="Maximisation bias (10,000 runs)", ylim=(0, 100))
ax.legend(fontsize=8)
labplot.save(fig, "lab08_maxbias")

print("\n(d) Taxi-v4: alpha = 0.1, eps = 0.1, 5,000 episodes, 5 runs; greedy policies on 200 fixed starts")
taxi = gym.make("Taxi-v4")
T, R = envs.model(taxi.unwrapped.P, 500, 6)
v = np.zeros(500)
for _ in range(1000):                                # value iteration, gamma = 1 (every step costs 1)
    v = (R + T @ v).max(axis=1)
starts = [taxi.reset(seed=20_000 + i)[0] for i in range(200)]
print("  optimal (value iteration on Taxi's model): average return %.2f over the 200 starts" % v[starts].mean())
fig, ax = plt.subplots(figsize=(6.4, 3.6))
with rl.Timer() as t:
    for j, m in enumerate(NAMES):
        res, curves = [], []
        for r in range(5):
            Q, sums = C.learn(taxi, m, 5000, 0.1, 0.1, seed=r)
            res.append(C.greedy_return(taxi, Q, 200, 20_000))
            curves.append(sums)
        print("  %-15s greedy return per run: %s" % (NAMES[m], " ".join("%.2f" % x for x in res)))
        ax.plot(np.arange(1, 5001), rl.smooth(np.mean(curves, axis=0), 50), label=NAMES[m], color=labplot.PALETTE[j],
                ls=labplot.LINES[j])
print("  (%.0f s)" % t.seconds)
ax.axhline(v[starts].mean(), color="0.4", lw=2.5, alpha=0.5, label="optimal greedy return")
ax.set(xlabel="episode", ylabel="return (5 runs, smoothed over 50)", title="Taxi-v4", ylim=(-250, 20))
ax.legend(fontsize=8)
labplot.save(fig, "lab08_taxi")
