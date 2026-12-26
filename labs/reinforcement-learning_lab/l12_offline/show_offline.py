"""show_offline.py (Lab 12): learning from logged CartPole data. On the expert's logs: behaviour cloning, offline DQN
and CQL, and what happens to the values (no return can exceed 1 / (1 - 0.99) = 100). On mixed logs from a weak
heuristic and a random player: whether each method does better than the data. DAgger against behaviour cloning
with the same number of expert-labelled states. About 7 minutes on one CPU thread."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import labplot  # noqa: E402
import rl  # noqa: E402
import offline as O  # noqa: E402

labplot.setup()
rl.threads()
print(rl.show_device())
lean = lambda s: int(s[2] > 0)                       # noqa: E731  a weak heuristic: push the way the pole leans
expert_data = O.collect(O.expert_act, 10, 0.0, seed=1000)
mixed = [O.collect(lean, 50, 0.3, seed=3000), O.collect(lean, 50, 1.0, seed=4000)]
mixed = {k: np.concatenate([m[k] for m in mixed]) for k in mixed[0]}
print("Data: the expert, 10 episodes (%d transitions, mean return %.0f); mixed, 50 episodes of the lean heuristic "
      "with 30%% random actions and 50 of a random player (%d transitions, mean return %.1f, best %.0f)"
      % (len(expert_data["s"]), expert_data["returns"].mean(), len(mixed["s"]), mixed["returns"].mean(),
         mixed["returns"].max()))
print("The lean heuristic alone: %.1f over 20 episodes" % np.mean(rl.evaluate("CartPole-v1", lean, 20)))

fig, axes = plt.subplots(1, 3, figsize=(14, 3.8))
summary = {}
for dname, data in (("expert logs", expert_data), ("mixed logs", mixed)):
    print("\n%s: three seeds of each method (greedy return over 20 episodes; mean max_a Q over the logged states)"
          % dname.capitalize())
    for j, (mname, alpha) in enumerate((("behaviour cloning", None), ("offline DQN", 0.0), ("CQL, alpha = 1", 1.0))):
        scores, curves = [], []
        with rl.Timer() as t:
            for seed in range(3):
                if alpha is None:
                    net = O.train_bc(data["s"], data["a"], seed=seed)
                else:
                    net, qm = O.train_offline(data, alpha, seed=seed)
                    curves.append(qm)
                scores.append(np.mean(O.greedy_returns(net)))
        summary[(dname, mname)] = scores
        extra = "; mean max Q after 10,000 steps %s" % " ".join("%.0f" % c[-1] for c in curves) if curves else ""
        print("  %-18s %s (mean %.1f)%s  (%.0f s)" % (mname, " ".join("%.1f" % x for x in scores), np.mean(scores),
                                                      extra, t.seconds))
        if curves and dname == "expert logs":
            for k, c in enumerate(curves):
                axes[0].semilogy(np.arange(1, 21) * 500, c, color=labplot.PALETTE[j], ls=labplot.LINES[j], lw=1,
                                 label=mname if k == 0 else None)
axes[0].axhline(100, color="0.3", lw=1.5, ls=":", label="100: no return is larger")
axes[0].set(xlabel="gradient step", ylabel="mean max_a Q on the logged states (log)",
            title="Values learnt from the expert's logs")
axes[0].legend(fontsize=7)
names = ["behaviour cloning", "offline DQN", "CQL, alpha = 1"]
for j, dname in enumerate(("expert logs", "mixed logs")):
    vals = [np.mean(summary[(dname, m)]) for m in names]
    axes[1].bar(np.arange(3) + 0.38 * (j - 0.5), vals, width=0.38, color=["0.25", "0.7"][j], label=dname)
axes[1].axhline(mixed["returns"].mean(), color=labplot.PALETTE[3], ls="--", lw=1, label="mixed logs' own average")
axes[1].set(xticks=range(3), xticklabels=names, ylabel="greedy return (mean of 3 seeds)", ylim=(0, 520),
            title="What each method makes of the logs")
axes[1].legend(fontsize=7)

print("\nDAgger against behaviour cloning, the same number of expert-labelled states, 10 seeds")
sizes = [25, 50, 75, 100, 125, 150]
with rl.Timer() as t:
    dag = np.array([O.dagger(5, 25, seed=s) for s in range(10)])
    bcs = []
    for s in range(10):
        first, order = O.expert_order(s)
        bcs.append([np.mean(O.greedy_returns(O.train_bc(first["s"][order[:n]], first["a"][order[:n]], seed=s)))
                     for n in sizes])
    bcs = np.array(bcs)
for k, n in enumerate(sizes):
    print("  %3d labelled states: behaviour cloning %.1f, DAgger %.1f" % (n, bcs[:, k].mean(), dag[:, k].mean()))
print("  (%.0f s)" % t.seconds)
axes[2].plot(sizes, bcs.mean(axis=0), marker="o", color=labplot.PALETTE[0], ls=labplot.LINES[0],
             label="behaviour cloning: n states of an expert episode")
axes[2].plot(sizes, dag.mean(axis=0), marker="s", color=labplot.PALETTE[1], ls=labplot.LINES[1],
             label="DAgger: 25 of them, then 25 of the learner's a round")
axes[2].set(xlabel="expert-labelled states", ylabel="greedy return (10 seeds)", ylim=(0, 520),
            title="DAgger and behaviour cloning")
axes[2].legend(fontsize=7)
labplot.save(fig, "lab12_offline")
