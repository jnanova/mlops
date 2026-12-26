"""show_mc.py (Lab 5): Sutton and Barto's Figure 5.1 (the values of "stick on 20 or 21" after 10,000 and 500,000
games) against the exact values; Monte Carlo control with exploring starts and with an epsilon-soft policy, against
the exact optimal policy (Figure 5.2); five policies compared on the same 100,000 deals and by their exact values."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import mc  # noqa: E402

labplot.setup()
env = mc.make_env()
V_best, best = mc.exact()
V20, _ = mc.exact(mc.stick_on(20))
SUMS, SHOW = slice(12, 22), slice(1, 11)
print("Exact values from the rules (infinite deck): v(13, 2, usable ace) under 'stick on 20' = %.5f" % V20[13, 2, 1])

print("\n(a) First-visit Monte Carlo prediction of 'stick on 20 or 21' (Figure 5.1)")
fig, axes = plt.subplots(2, 3, figsize=(10, 6.2))
with rl.Timer() as t:
    for j, n in enumerate((10_000, 500_000)):
        V, N = mc.mc_predict(env, mc.stick_on(20), n, seed=0)
        for ace in (1, 0):
            e = V[SUMS, SHOW, ace] - V20[SUMS, SHOW, ace]
            print("  %7d games, %-15s RMS error against the exact values %.3f, largest %.3f (fewest visits to a state "
                  "%d)" % (n, "usable ace:" if ace else "no usable ace:", np.sqrt((e ** 2).mean()), np.abs(e).max(),
                           N[SUMS, SHOW, ace].min()))
            ax = axes[1 - ace, j]
            ax.imshow(V[SUMS, SHOW, ace], origin="lower", cmap="Greys", vmin=-1.6, vmax=1,
                      extent=(0.5, 10.5, 11.5, 21.5), aspect="auto")
            ax.set_title("%s games, %s" % (format(n, ","), "usable ace" if ace else "no usable ace"), fontsize=9)
for ace in (1, 0):
    ax = axes[1 - ace, 2]
    im = ax.imshow(V20[SUMS, SHOW, ace], origin="lower", cmap="Greys", vmin=-1.6, vmax=1,
                   extent=(0.5, 10.5, 11.5, 21.5), aspect="auto")
    ax.set_title("exact, %s" % ("usable ace" if ace else "no usable ace"), fontsize=9)
for ax in axes.ravel():
    ax.set(xticks=range(1, 11), xticklabels=["A"] + [str(i) for i in range(2, 11)], yticks=range(12, 22))
    ax.grid(False)
for ax in axes[1]:
    ax.set_xlabel("dealer showing")
for ax in axes[:, 0]:
    ax.set_ylabel("player sum")
fig.colorbar(im, ax=axes, shrink=0.6, label="v (expected reward)", ticks=[-1, -0.5, 0, 0.5, 1])
labplot.save(fig, "lab05_predict")
print("  (prediction: %.0f s)" % t.seconds)

print("\n(b) Control: exploring starts and epsilon-soft (epsilon = 0.1), 1,000,000 games each")
learnt = {}
with rl.Timer() as t:
    Q_es, pol_es = mc.mc_es(env, 1_000_000, seed=1)
print("  exploring starts: %.0f s" % t.seconds)
with rl.Timer() as t:
    Q_soft, pol_soft = mc.mc_soft(env, 1_000_000, 0.1, seed=1)
print("  epsilon-soft:     %.0f s" % t.seconds)
for name, pol, Q in (("exploring starts", pol_es, Q_es), ("epsilon-soft", pol_soft, Q_soft)):
    diff = pol[SUMS, SHOW] != best[SUMS, SHOW]
    print("  %-17s differs from the optimal policy in %d of 200 states: %s" % (
        name, diff.sum(), ", ".join("%d%s vs %s" % (s + 12, " (ace)" if a else "", "A" if d == 0 else d + 1)
                                    for s, d, a in zip(*np.nonzero(diff)))))
    learnt[name] = pol
fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
for ax, ace in zip(axes, (1, 0)):
    ax.imshow(best[SUMS, SHOW, ace], origin="lower", cmap="Greys", vmin=-0.2, vmax=2.5,
              extent=(0.5, 10.5, 11.5, 21.5), aspect="auto")
    for s in range(12, 22):
        for d in range(1, 11):
            if pol_es[s, d, ace] != best[s, d, ace]:
                ax.text(d, s, "x", ha="center", va="center", fontsize=11, fontweight="bold")
    ax.set(title="Optimal policy, %s\n(x: where exploring starts differ)" % ("usable ace" if ace else "no usable ace"),
           xlabel="dealer showing",
           ylabel="player sum", xticks=range(1, 11), xticklabels=["A"] + [str(i) for i in range(2, 11)],
           yticks=range(12, 22))
    ax.text(5.5, 20.3, "STICK", ha="center", fontsize=10)
    ax.text(5.5 if ace else 8.5, 14.3, "HIT", ha="center", fontsize=10)
    ax.grid(False)
labplot.save(fig, "lab05_policy")

print("\n(c) Five policies on the same 100,000 deals (seeds 1,000,000 onwards), and their exact values per game")
policies = {"stick on 20 or 21": mc.stick_on(20), "stick on 17 (the dealer's rule)": mc.stick_on(17),
            "learnt by exploring starts": pol_es, "learnt by epsilon-soft": pol_soft, "optimal (exact)": best}
res = {}
with rl.Timer() as t:
    for name, pol in policies.items():
        res[name] = mc.outcomes(env, pol, 100_000, seed=1_000_000)
for name, r in res.items():
    m, lo, hi = rl.mean_ci(r)
    dm, dlo, dhi = mc.paired(r, res["optimal (exact)"])
    print("  %-32s win %.3f draw %.3f lose %.3f   mean reward %+.4f (%+.4f to %+.4f)   minus optimal %+.4f "
          "(%+.4f to %+.4f)   exact %+.4f" % (name, (r == 1).mean(), (r == 0).mean(), (r == -1).mean(), m, lo, hi,
                                           dm, dlo, dhi, mc.game_value(policies[name])))
print("  (%.0f s)" % t.seconds)
fig, ax = plt.subplots(figsize=(7, 3.4))
names = list(res)
left = np.zeros(len(names))
for j, (lab, val) in enumerate((("win", 1), ("draw", 0), ("lose", -1))):
    share = np.array([(res[n] == val).mean() for n in names])
    ax.barh(names, share, left=left, color=["0.25", "0.65", "0.88"][j], edgecolor="white", label=lab)
    for y, (l, w) in enumerate(zip(left, share)):
        ax.text(l + w / 2, y, "%.1f%%" % (100 * w), ha="center", va="center", fontsize=8,
                color="white" if j == 0 else "black")
    left += share
ax.invert_yaxis()
ax.set(xlim=(0, 1), xlabel="share of 100,000 games", title="The same deals, five policies")
ax.legend(ncol=3, fontsize=8, loc="lower center", bbox_to_anchor=(0.5, -0.36))
labplot.save(fig, "lab05_outcomes")
