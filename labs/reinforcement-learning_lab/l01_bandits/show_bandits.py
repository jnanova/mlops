"""show_bandits.py (Lab 1): the experiments of Sutton and Barto's Chapter 2 on the 10-armed testbed, and four
versions of a message tested as a bandit with 0/1 rewards. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import bandits as B  # noqa: E402

RUNS, STEPS, K = 2000, 1000, 10
labplot.setup()


def run(rule, seed=0, shift=0.0, **kw):
    """Plays every run of a fresh testbed (seed) with rule(state, t, rng); returns (average reward, share of runs
    on their best arm) at each step."""
    g = rl.rng(seed + 1)
    tb = B.Testbed(RUNS, K, rl.rng(seed), shift)
    acts, rews = B.play(tb, lambda st, t: rule(st, t, g), STEPS, K, g, **kw)
    return rews.mean(axis=1), (acts == tb.best[None, :]).mean(axis=1)


def show(curves):
    for label, (avg, opt) in curves.items():
        print("  %-34s" % label + "   ".join("step %4d: reward %.2f, best arm %3.0f%%"
                                             % (s, avg[s - 1], 100 * opt[s - 1]) for s in (100, 1000)))


def chart(curves, name, which, title, ylabel):
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for j, (label, v) in enumerate(curves.items()):
        ax.plot(np.arange(1, STEPS + 1), v[which] * (100 if which else 1), label=label, lw=1,
                color=labplot.PALETTE[j], ls=labplot.LINES[j])
    ax.set(xlabel="step", ylabel=ylabel, title=title)
    ax.legend()
    labplot.save(fig, name)


eps = lambda e: (lambda st, t, g: B.eps_greedy(st["q"], e, g))          # noqa: E731
with rl.Timer() as tm:
    print("(a) epsilon-greedy with sample averages: %d runs of %d steps" % (RUNS, STEPS))
    a = {"greedy (eps = 0)": run(eps(0.0)), "eps = 0.01": run(eps(0.01)), "eps = 0.1": run(eps(0.1))}
    show(a)
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for j, (label, (avg, opt)) in enumerate(a.items()):
        sty = {"label": label, "lw": 1, "color": labplot.PALETTE[j], "ls": labplot.LINES[j]}
        ax[0].plot(np.arange(1, STEPS + 1), avg, **sty)
        ax[1].plot(np.arange(1, STEPS + 1), 100 * opt, **sty)
    ax[0].set(xlabel="step", ylabel="average reward", title="Average reward over 2,000 runs")
    ax[1].set(xlabel="step", ylabel="% of runs on their best arm", title="How often the best arm is played")
    ax[1].legend()
    labplot.save(fig, "lab01_epsgreedy")

    print("(b) optimistic starts: greedy with Q1 = 5 against eps = 0.1 with Q1 = 0, both with alpha = 0.1")
    b = {"optimistic greedy, Q1 = 5": run(eps(0.0), alpha=0.1, q0=5.0),
         "realistic eps = 0.1, Q1 = 0": run(eps(0.1), alpha=0.1)}
    show(b)
    print("  best arm, optimistic, steps 1 to 12 (%%): %s"
          % " ".join("%.0f" % (100 * v) for v in b["optimistic greedy, Q1 = 5"][1][:12]))
    chart(b, "lab01_optimistic", 1, "Optimistic starting values", "% of runs on their best arm")

    print("(c) UCB1 with c = 2 against epsilon-greedy with eps = 0.1")
    c = {"UCB, c = 2": run(lambda st, t, g: B.ucb(st["q"], st["n"], t, 2.0, g)), "eps-greedy, eps = 0.1": a["eps = 0.1"]}
    show(c)
    print("  UCB's average reward at steps 10, 11 and 12: %.2f %.2f %.2f" % tuple(c["UCB, c = 2"][0][9:12]))
    chart(c, "lab01_ucb", 0, "Upper confidence bounds", "average reward")

    print("(d) the gradient bandit, on a testbed whose true values are drawn from N(4, 1)")
    grad = lambda st, t, g: B.sample(B.softmax(st["h"]), g)            # noqa: E731
    d = {}
    for alpha in (0.1, 0.4):
        d["alpha = %.1f, with baseline" % alpha] = run(grad, shift=4.0, alpha=alpha, learn="gradient")
        d["alpha = %.1f, without baseline" % alpha] = run(grad, shift=4.0, alpha=alpha, learn="gradient_nobase")
    show(d)
    chart(d, "lab01_gradient", 1, "The gradient bandit (true values near +4)", "% of runs on their best arm")

    print("(e) parameter study: average reward over the first 1,000 steps")
    study = {"eps-greedy (eps)": ([1 / 128, 1 / 64, 1 / 32, 1 / 16, 1 / 8, 1 / 4], lambda p: run(eps(p))),
             "gradient bandit (alpha)": ([1 / 32, 1 / 16, 1 / 8, 1 / 4, 1 / 2, 1, 2],
                                         lambda p: run(grad, alpha=p, learn="gradient")),
             "UCB (c)": ([1 / 16, 1 / 8, 1 / 4, 1 / 2, 1, 2, 4],
                         lambda p: run(lambda st, t, g: B.ucb(st["q"], st["n"], t, p, g))),
             "greedy, optimistic (Q1)": ([1 / 4, 1 / 2, 1, 2, 4], lambda p: run(eps(0.0), alpha=0.1, q0=p))}
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for j, (label, (ps, f)) in enumerate(study.items()):
        vals = [f(p)[0].mean() for p in ps]
        print("  %-26s" % label + " ".join("%s: %.3f" % (("1/%d" % round(1 / p)) if p < 1 else "%g" % p, v)
                                           for p, v in zip(ps, vals)))
        ax.plot(ps, vals, marker="osD^"[j], ms=4, label=label, color=labplot.PALETTE[j], ls=labplot.LINES[j])
    ax.set_xscale("log", base=2)
    ax.set(xlabel="eps, alpha, c or Q1 (log scale)", ylabel="average reward, steps 1 to 1,000",
           title="A parameter study of four methods")
    ax.legend(fontsize=8)
    labplot.save(fig, "lab01_params")

    print("(f) four versions of a message, clicked with probabilities 4.0%, 5.0%, 5.5% and 4.5%: 1,000 runs of "
          "10,000 showings")
    P = [0.040, 0.050, 0.055, 0.045]
    T, R = 10_000, 1000
    rules = {"A/B test (each version in turn)": lambda st, t, g: np.full(R, (t - 1) % 4),
             "eps-greedy, eps = 0.1": lambda st, t, g: B.eps_greedy(st["q"], 0.1, g),
             "UCB1, c = sqrt(2)": lambda st, t, g: B.ucb(st["q"], st["n"], t, np.sqrt(2), g),
             "Thompson sampling": lambda st, t, g: B.thompson_bernoulli(st["s"], st["n"], g)}
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    for i, (label, rule) in enumerate(rules.items()):
        g = rl.rng(100 + i)
        bb = B.BernoulliBandit(R, P, rl.rng(7))
        acts, rews = B.play(bb, lambda st, t: rule(st, t, g), T, 4, g)
        reg = B.regret(bb.means, acts)
        share = np.array([(acts[-1000:] == k).mean() for k in range(4)])
        print("  %-32s clicks %.0f of the 550 expected from the best version alone; regret %4.1f;  share of "
              "the last 1,000 showings: %s" % (label, rews.sum(axis=0).mean(), reg[-1].mean(),
                                                 " ".join("%.2f" % s for s in share)))
        ax[0].plot(np.arange(1, T + 1), reg.mean(axis=1), label=label, lw=1.2, color=labplot.PALETTE[i],
                   ls=labplot.LINES[i])
        ax[1].bar(np.arange(4) + 0.2 * (i - 1.5), share, width=0.2, label=label, color=labplot.PALETTE[i],
                  hatch=["", "///", "...", "xx"][i], edgecolor="white")
    ax[0].set(xlabel="showing", ylabel="cumulative regret (clicks lost)", title="Clicks lost to exploring")
    ax[1].set(xticks=range(4), xticklabels=["4.0%", "5.0%", "5.5%", "4.5%"], xlabel="version (its click rate)",
              ylabel="share of showings 9,001 to 10,000", title="Where the showings go at the end")
    ax[0].legend(fontsize=8)
    labplot.save(fig, "lab01_messages")
print("time: %.0f s" % tm.seconds)
