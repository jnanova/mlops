"""show_contextual.py (Lab 2): the foods as a contextual bandit. Part 1 learns online, product after product, with
LinUCB and with epsilon-greedy ridge regression, against a classifier told every grade in hindsight. Part 2
logs one choice per product with a known logger and estimates the value of other policies from the logs alone, with
IPS, self-normalised IPS, the direct method and doubly robust, against their true values."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import contextual as C  # noqa: E402

labplot.setup()
df = C.load_foods()
X = C.contexts(df)
y = np.array([C.ARMS.index(g) for g in df["grade"]])
n, d = X.shape
k = len(C.ARMS)
print("%d products, %d numbers of context each; the grades: %s" %
      (n, d, ", ".join("%s %d" % (a, c) for a, c in zip(C.ARMS, np.bincount(y, minlength=k)))))
print("always 'e' is right for %.1f%% of the products" % (100 * (y == 4).mean()))


def online(kind, order, seed, alpha=1.0, eps=0.1):
    """plays the products in `order`; returns the 0/1 rewards and the final learner"""
    g = rl.rng(seed)
    lu = C.LinUCB(k, d, alpha if kind == "linucb" else 0.0)
    out = np.zeros(n)
    for t, i in enumerate(order):
        x = X[i]
        if kind == "random":
            a = int(g.integers(k))
        elif kind == "eps" and g.random() < eps:
            a = int(g.integers(k))
        else:
            a = lu.choose(x, g)
        r = float(a == y[i])
        if kind != "random":
            lu.update(x, a, r)
        out[t] = r
    return out, lu


SEEDS = 5
methods = {"random arm": ("random", {}), "eps-greedy ridge, eps = 0.1": ("eps", {"eps": 0.1}),
           "eps-greedy ridge, eps = 0.02": ("eps", {"eps": 0.02}),
           "LinUCB, alpha = 0.3": ("linucb", {"alpha": 0.3}), "LinUCB, alpha = 1": ("linucb", {"alpha": 1.0}),
           "LinUCB, alpha = 3": ("linucb", {"alpha": 3.0})}


def softmax_regression(X, y, k, steps=3000, lr=1.0, l2=1e-4):
    """a classifier told every grade: multinomial logistic regression by gradient descent"""
    W = np.zeros((X.shape[1], k))
    Y = np.eye(k)[y]
    for _ in range(steps):
        Z = X @ W
        P = np.exp(Z - Z.max(axis=1, keepdims=True))
        P /= P.sum(axis=1, keepdims=True)
        W -= lr * (X.T @ (P - Y) / len(X) + l2 * W)
    return W


ceiling = float(((X @ softmax_regression(X, y, k)).argmax(axis=1) == y).mean())
print("a classifier told every grade (softmax regression fitted to all %d products, in hindsight): %.3f right"
      % (n, ceiling))
print("\nPart 1. Online, %d products in a random order, %d orders" % (n, SEEDS))
curves = {}
with rl.Timer() as tm:
    for label, (kind, kw) in methods.items():
        R = np.array([online(kind, rl.rng(s).permutation(n), 100 + s, **kw)[0] for s in range(SEEDS)])
        cum = R.cumsum(axis=1) / np.arange(1, n + 1)
        curves[label] = cum
        print("  %-36s right after 500: %.3f   after all %d: %.3f (sd over orders %.3f)   last 1,000: %.3f"
              % (label, cum[:, 499].mean(), n, cum[:, -1].mean(), cum[:, -1].std(), R[:, -1000:].mean()))
print("  (part 1 took %.0f s)" % tm.seconds)
fig, ax = plt.subplots(figsize=(6.6, 3.8))
for j, (label, cum) in enumerate(curves.items()):
    ax.plot(np.arange(1, n + 1), cum.mean(axis=0), label=label, lw=1.3, color=labplot.PALETTE[j],
            ls=labplot.LINES[j])
ax.axhline(ceiling, color="0.4", lw=2.5, alpha=0.5, label="classifier told every grade, in hindsight")
ax.set(xlabel="products seen", ylabel="share of rewards so far", ylim=(0, 0.8),
       title="Learning the grade from rewards alone")
ax.legend(fontsize=7.5)
labplot.save(fig, "lab02_online")

# ---------------------------------------------------------------- part 2: evaluating policies from logs
print("\nPart 2. Off-policy evaluation: one logged choice per product, then the value of other policies")
g = rl.rng(7)
half = g.permutation(n)
tr, ev = half[: n // 2], half[n // 2:]
full = C.LinUCB(k, d, 0.0)
for i in tr:                                       # a model of the grades, trained with full labels on one half
    for b in range(k):
        full.update(X[i], b, float(b == y[i]))
Xe, ye = X[ev], y[ev]
S = full.scores(Xe)
targets = {"greedy model": S.argmax(axis=1), "always e": np.full(len(ev), 4),
           "model, but never e": S[:, :4].argmax(axis=1)}
truth = {t: float((a == ye).mean()) for t, a in targets.items()}


def soft(scores, temp):
    z = np.exp((scores - scores.max(axis=1, keepdims=True)) / temp)
    return z / z.sum(axis=1, keepdims=True)


weak = C.LinUCB(k, d, 0.0)                          # the logger of the second kind: a weak model, made softer
for i in tr[:200]:
    for b in range(k):
        weak.update(X[i], b, float(b == y[i]))
P2 = 0.75 * soft(weak.scores(Xe), 0.1) + 0.25 / k   # three parts the weak model's softmax, one part uniform
loggers = {"uniform logger (p = 0.2)": np.full((len(ev), k), 1 / k),
           "model-based logger (p from %.2f to %.2f)" % (P2.min(), P2.max()): P2}
REPS = 300
results = {}
for lname, P in loggers.items():
    est = {t: {e: [] for e in ("IPS", "SNIPS", "DM", "DR")} for t in targets}
    for rep in range(REPS):
        gg = rl.rng(1000 + rep)
        u = gg.random((len(ev), 1))
        logged = np.minimum((np.cumsum(P, axis=1) < u).sum(axis=1), k - 1)
        p = P[np.arange(len(ev)), logged]
        r = (logged == ye).astype(float)
        rhat = C.fit_rewards(Xe, logged, r, k)
        for t, a in targets.items():
            est[t]["IPS"].append(C.ips(a, logged, r, p))
            est[t]["SNIPS"].append(C.snips(a, logged, r, p))
            est[t]["DM"].append(C.direct(a, rhat))
            est[t]["DR"].append(C.doubly_robust(a, logged, r, p, rhat))
    results[lname] = est
    print("  %s, %d logs of %d products each:" % (lname, REPS, len(ev)))
    for t in targets:
        print("    %-20s true value %.3f   " % (t, truth[t]) + "   ".join(
            "%s %.3f (bias %+.3f, sd %.3f)" % (e, np.mean(v), np.mean(v) - truth[t], np.std(v))
            for e, v in est[t].items()))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
for ax, (lname, est) in zip(axes, results.items()):
    pos = 0
    ticks, labels = [], []
    for j, t in enumerate(targets):
        for m, e in enumerate(("IPS", "SNIPS", "DM", "DR")):
            v = est[t][e]
            ax.boxplot([v], positions=[pos], widths=0.6, showfliers=False,
                       medianprops={"color": labplot.PALETTE[m]}, boxprops={"color": labplot.PALETTE[m]})
            ticks.append(pos)
            labels.append(e)
            pos += 1
        ax.hlines(truth[t], pos - 4.5, pos - 0.5, colors="k", lw=1.2, linestyles=":")
        ax.text(pos - 2.5, 0.02, t, ha="center", fontsize=8)
        pos += 1
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=7, rotation=90)
    ax.set(title=lname.split(" (")[0], ylim=(0, 0.75))
axes[0].set_ylabel("estimated value (share right)")
labplot.save(fig, "lab02_ope")
