"""show_td.py (Lab 7): Sutton and Barto's Example 6.2 (TD(0) against constant-alpha MC on the 5-state walk), batch
updating (and Example 6.4), Figure 7.2 (n-step TD on the 19-state walk) and its TD(lambda) counterpart."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import td  # noqa: E402

labplot.setup()
true5 = td.RandomWalk(5).true_values()
print("(a) TD(0), alpha = 0.1, one run: the estimates after 0, 1, 10 and 100 episodes (true: 1/6 ... 5/6)")
fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
V = np.full(5, 0.5)
eps = td.episodes(5, 100, seed=0)
shown = {0: V.copy()}
for i, e in enumerate(eps, 1):
    td.td0(V, e, 0.1)
    if i in (1, 10, 100):
        shown[i] = V.copy()
for j, (k, v) in enumerate(shown.items()):
    print("  after %3d: %s" % (k, " ".join("%.3f" % x for x in v)))
    axes[0].plot(range(5), v, marker="o", ms=4, label="%d episode%s" % (k, "" if k == 1 else "s"),
                 color=labplot.PALETTE[j], ls=labplot.LINES[j])
axes[0].plot(range(5), true5, color="0.4", lw=2.5, alpha=0.5, label="true values")
axes[0].set(xticks=range(5), xticklabels=list("ABCDE"), xlabel="state", ylabel="estimated value",
            title="TD(0) estimates, alpha = 0.1")
axes[0].legend(fontsize=7)

print("\n(b) RMS error over the five states, averaged over 100 runs (Example 6.2)")
settings = [("TD", 0.15), ("TD", 0.1), ("TD", 0.05), ("MC", 0.01), ("MC", 0.02), ("MC", 0.03), ("MC", 0.04)]
runs = [td.episodes(5, 100, seed=1000 + r) for r in range(100)]
with rl.Timer() as t:
    for j, (kind, alpha) in enumerate(settings):
        err = np.zeros(101)
        for eps in runs:
            V = np.full(5, 0.5)
            err[0] += td.rms(V, true5) / 100
            for i, e in enumerate(eps, 1):
                (td.td0 if kind == "TD" else td.mc)(V, e, alpha)
                err[i] += td.rms(V, true5) / 100
        print("  %s, alpha = %.2f: after 10 episodes %.3f, 50: %.3f, 100: %.3f" % (kind, alpha, err[10], err[50],
                                                                                err[100]))
        axes[1].plot(err, label="%s, alpha = %.2f" % (kind, alpha), lw=1.1, color=labplot.PALETTE[j],
                     ls=labplot.LINES[j])
print("  (%.1f s)" % t.seconds)
axes[1].set(xlabel="episodes", ylabel="RMS error (100 runs)", title="TD(0) against constant-alpha MC", ylim=(0, 0.25))
axes[1].legend(fontsize=7, ncol=2)

print("\n(c) Batch updating: after each episode, the values that batch MC and batch TD converge to (100 runs)")
err_mc, err_td = np.zeros(100), np.zeros(100)
for eps in runs:
    for i in range(1, 101):
        for kind, err in (("mc", err_mc), ("td", err_td)):
            V = (td.batch_mc if kind == "mc" else td.batch_td)(eps[:i], 5)
            seen = np.zeros(5, bool)
            for e in eps[:i]:
                for s, *_ in e:
                    seen[s] = True
            V = np.where(seen, V, 0.5)                # a state not yet visited keeps its first estimate
            err[i - 1] += td.rms(V, true5) / 100
for i in (10, 50, 100):
    print("  after %3d episodes: batch MC %.3f, batch TD %.3f" % (i, err_mc[i - 1], err_td[i - 1]))
axes[2].plot(range(1, 101), err_mc, label="batch MC", color=labplot.PALETTE[3], ls=labplot.LINES[0])
axes[2].plot(range(1, 101), err_td, label="batch TD", color=labplot.PALETTE[0], ls=labplot.LINES[1])
axes[2].set(xlabel="episodes", ylabel="RMS error (100 runs)", title="Batch training", ylim=(0, 0.25))
axes[2].legend(fontsize=8)
labplot.save(fig, "lab07_walk")
ex = [[(0, 0.0, 1, False), (1, 0.0, -1, True)]] + [[(1, 1.0, -1, True)]] * 6 + [[(1, 0.0, -1, True)]]
print("  Example 6.4 (A, 0, B, 0; B, 1 six times; B, 0): batch MC V(A) = %.2f, V(B) = %.2f; batch TD V(A) = %.2f, "
      "V(B) = %.2f" % (*td.batch_mc(ex, 2), *td.batch_td(ex, 2)))

print("\n(d) The 19-state walk: average RMS error over the first 10 episodes and 100 runs (Figure 7.2), and TD(lambda)")
true19 = td.RandomWalk(19, -1.0).true_values()
runs19 = [td.episodes(19, 10, seed=5000 + r, left=-1.0) for r in range(100)]
alphas = np.round(np.arange(0.0, 1.01, 0.1), 2)


def sweep(update, params):
    res = {}
    for p in params:
        res[p] = []
        for a in alphas:
            tot = 0.0
            for eps in runs19:
                V = np.zeros(19)
                for e in eps:
                    update(V, e, p, a)
                    tot += td.rms(V, true19)
            res[p].append(tot / (10 * len(runs19)))
    return res


fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
with rl.Timer() as t, np.errstate(over="ignore", invalid="ignore"):   # large alpha and lambda diverge
    ns = sweep(td.nstep, [1, 2, 4, 8, 16, 32, 64])
    lams = sweep(td.td_lambda, [0.0, 0.4, 0.8, 0.9, 0.95, 0.975])
for ax, res, name in ((axes[0], ns, "n"), (axes[1], lams, "lambda")):
    for j, (p, err) in enumerate(res.items()):
        best = int(np.nanargmin(err))
        print("  %s = %-5g best alpha %.1f, error %.3f;  errors for alpha 0.1 ... 1.0: %s" % (
            name, p, alphas[best], err[best], " ".join("%.2f" % e if e < 9.99 else ">10" for e in err[1:])))
        err = np.nan_to_num(err, nan=1e9, posinf=1e9)
        ax.plot(alphas, np.minimum(err, 0.56), marker="o", ms=3, label="%s = %g" % (name, p),
                color=labplot.PALETTE[j % 8], ls=labplot.LINES[j % 8])
    ax.set(xlabel="alpha", ylim=(0.25, 0.56), title="n-step TD" if name == "n" else "TD(lambda), accumulating traces")
    ax.legend(fontsize=7, ncol=2)
axes[0].set_ylabel("average RMS error, first 10 episodes")
print("  (%.0f s)" % t.seconds)
labplot.save(fig, "lab07_nstep")
