"""show_offpolicy.py (Lab 6): Sutton and Barto's Figure 5.3 (ordinary against weighted importance sampling on one
blackjack state) and Figure 5.4 (the loop with infinite variance); ordinary against per-decision importance sampling
on the canteen as the horizon grows; how often the bootstrap interval of the weighted estimate covers the truth."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import gymnasium as gym  # noqa: E402
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import envs  # noqa: E402
import labplot  # noqa: E402
import rl  # noqa: E402
import offpolicy as O  # noqa: E402

labplot.setup()
TRUE_BJ = -0.27720                       # exact, from the rules (Lab 5's mc.exact); the book's estimate is -0.27726
print("(a) Blackjack: the value of (13, 2, usable ace) under 'stick on 20' from random play; 100 runs of 10,000 "
      "games")
env = O.make_blackjack()
N = 10_000
err_o, err_w = np.zeros(N), np.zeros(N)
with rl.Timer() as t:
    for run in range(100):
        G, rho = O.blackjack_logs(env, N, seed=run)
        o, w = O.running_is(G, rho)
        err_o += (o - TRUE_BJ) ** 2 / 100
        err_w += (w - TRUE_BJ) ** 2 / 100
for n in (10, 100, 1000, 10_000):
    print("  after %6d games: mean squared error, ordinary %.4f, weighted %.4f" % (n, err_o[n - 1], err_w[n - 1]))
print("  (%.0f s)" % t.seconds)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
x = np.arange(1, N + 1)
ax.loglog(x, err_o, label="ordinary importance sampling", color=labplot.PALETTE[0], ls=labplot.LINES[0])
ax.loglog(x, err_w, label="weighted importance sampling", color=labplot.PALETTE[1], ls=labplot.LINES[1])
ax.set(xlabel="episodes (log scale)", ylabel="mean squared error (log scale)",
       title="One blackjack state, evaluated off-policy (100 runs)")
ax.legend()
labplot.save(fig, "lab06_blackjack")

print("\n(b) The loop (Example 5.5): ten runs of 1,000,000 episodes; the true value is 1")
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for run in range(10):
    G, rho = O.loop_logs(1_000_000, rl.rng(run))
    o, w = O.running_is(G, rho)
    print("  run %d: ordinary after 1,000: %.3f, 100,000: %.3f, 1,000,000: %.3f; weighted after 1,000,000: %.3f; "
          "largest ratio %.0f" % (run, o[999], o[99_999], o[-1], w[-1], rho.max()))
    ax.semilogx(np.arange(1, 1_000_001)[::97], o[::97], lw=0.8, color=labplot.PALETTE[run % 8],
                ls=labplot.LINES[run % 8])
ax.axhline(1.0, color="0.4", lw=2.5, alpha=0.5)
ax.set(xlabel="episodes (log scale)", ylabel="ordinary importance-sampling estimate", ylim=(0, 3),
       title="Infinite variance: ten runs that do not settle")
labplot.save(fig, "lab06_loop")

print("\n(c) The canteen: the target 'order up to 17 when 2 or fewer are left' from logs of a manager who departs "
      "from it\n    with probability eps; gamma = 0.99, 2,000 episodes per case, from an empty shelf")
envs.register()
canteen = gym.make("Canteen-v0", max_episode_steps=10_000)
c = envs.Canteen()
T, Rm = envs.model(c.P, 21, 21)
target = np.array([17 - s if s <= 2 else 0 for s in range(21)])
pi = np.zeros((21, 21))
pi[np.arange(21), target] = 1
T_pi, r_pi = np.einsum("sa,sat->st", pi, T), (pi * Rm).sum(axis=1)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for j, eps in enumerate((0.1, 0.3)):
    sd_o, sd_p = [], []
    for days in (5, 10, 20, 30):
        v = np.zeros(21)
        for _ in range(days):
            v = r_pi + 0.99 * T_pi @ v
        R, W = O.canteen_logs(canteen, target, eps, days, 2000, seed=1000 * days)
        a, b = O.ordinary_is(R, W, 0.99), O.per_decision_is(R, W, 0.99)
        ma, la, ha = rl.mean_ci(a)
        mb, lb, hb = rl.mean_ci(b)
        sd_o.append(a.std() if a.std() > 0 else np.nan)     # every estimate 0: no point on a log scale
        sd_p.append(b.std())
        print("  eps %.1f, %2d days: true %6.1f | ordinary %7.1f (%7.1f to %7.1f), sd %7.0f | per-decision %6.1f "
              "(%6.1f to %6.1f), sd %6.0f | episodes that follow the target throughout: %.1f%%"
              % (eps, days, v[0], ma, la, ha, a.std(), mb, lb, hb, b.std(), 100 * (W.prod(axis=1) > 0).mean()))
    ax.semilogy([5, 10, 20, 30], sd_o, marker="o", color=labplot.PALETTE[j], ls=labplot.LINES[0],
                label="ordinary, eps = %.1f" % eps)
    ax.semilogy([5, 10, 20, 30], sd_p, marker="s", color=labplot.PALETTE[j], ls=labplot.LINES[1],
                label="per-decision, eps = %.1f" % eps)
ax.set(xlabel="days in an episode", ylabel="sd of one episode's estimate (Rs, log)",
       title="The canteen from a manager's logs", xticks=[5, 10, 20, 30])
ax.legend(fontsize=8)
labplot.save(fig, "lab06_canteen")

print("\n(d) Does the 95% bootstrap interval of the weighted estimate cover the truth? 200 sets of 1,000 games")
cover, widths = 0, []
with rl.Timer() as t:
    for rep in range(200):
        G, rho = O.blackjack_logs(env, 1000, seed=10_000 + rep)
        est, lo, hi = O.wis_interval(G, rho, n_boot=1000, seed=rep)
        cover += lo <= TRUE_BJ <= hi
        widths.append(hi - lo)
print("  covered %d of 200 (%.1f%%); average width %.3f  (%.0f s)" % (cover, cover / 2, np.mean(widths), t.seconds))
