"""show_eval.py (Lab 14): an evaluation of the course's agents as a report would give it: success with a
confidence interval, the difference between two agents with a paired interval, reliability over repeated attempts
(pass^k against pass@k), robustness to reworded questions, and checks of how the answers were reached. Prints the
numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import agent  # noqa: E402
import evaluate as E  # noqa: E402

gen.seed(14)
gen.threads()
labplot.setup()
cat = agent.catalogue()
test = agent.catalogue("test")
KINDS = ("lookup", "scale", "compare", "basket")
tasks = agent.make_tasks(test, 100, seed=1401, kinds=KINDS)
models = {n: agent.load_agent(n) for n in ("foodagent", "foodagent-weak")}


def run(name, tk, t=0.0, gen_=None):
    model, tok = models[name]
    shop = agent.Shop(cat)
    tr = agent.run_agent(agent.model_policy(model, tok, t=t, gen=gen_), tk, shop)
    return tr, agent.check(tk, tr["answer"], shop)


res = {}
for name in models:
    out = [run(name, tk) for tk in tasks]
    res[name] = out
    ok = np.array([o for _, o in out], dtype=float)
    lo, hi = E.bootstrap_ci(ok, 4000, 0.95, np.random.default_rng(1402))
    print("%-15s greedy success %.2f, 95%% interval %.2f to %.2f (100 tasks)" % (name, ok.mean(), lo, hi))
a = np.array([o for _, o in res["foodagent"]], dtype=float)
b = np.array([o for _, o in res["foodagent-weak"]], dtype=float)
lo, hi = E.paired_ci(a, b, 4000, 0.95, np.random.default_rng(1403))
r = np.random.default_rng(1404)
d = a[r.integers(0, 100, (4000, 100))].mean(1) - b[r.integers(0, 100, (4000, 100))].mean(1)
print("difference foodagent - foodagent-weak: %.2f, paired 95%% interval %.2f to %.2f (resampling the two "
      "independently: %.2f to %.2f)" % (a.mean() - b.mean(), lo, hi, np.quantile(d, 0.025), np.quantile(d, 0.975)))
print("tasks where they differ: %d (foodagent right only %d, weak right only %d)" % (
    (a != b).sum(), ((a == 1) & (b == 0)).sum(), ((a == 0) & (b == 1)).sum()))

# reliability: n attempts at temperature 0.7
N = 8
sub = tasks[:60]
g = torch.Generator().manual_seed(1406)
counts = {name: [] for name in models}
with gen.Timer() as tm:
    for name in models:
        for tk in sub:
            counts[name].append(sum(run(name, tk, 0.7, g)[1] for _ in range(N)))
print("\n%d attempts at each of %d tasks, temperature 0.7 (%.0f s):" % (N, len(sub), tm.seconds))
curves = {}
for name in models:
    c = counts[name]
    pk = [np.mean([E.pass_hat_k(N, ci, k) for ci in c]) for k in range(1, N + 1)]
    pa = [np.mean([1 - E.pass_hat_k(N, N - ci, k) for ci in c]) for k in range(1, N + 1)]
    curves[name] = (pa, pk)
    print("  %-15s pass@1 %.2f; pass@8 %.2f; pass^2 %.2f; pass^4 %.2f; pass^8 %.2f" % (
        name, pk[0], pa[-1], pk[1], pk[3], pk[-1]))
fig, ax = plt.subplots(figsize=(6.2, 3.3))
for k, name in enumerate(models):
    pa, pk = curves[name]
    ax.plot(range(1, N + 1), pa, marker="o", color=labplot.PALETTE[k], label="%s pass@k" % name)
    ax.plot(range(1, N + 1), pk, marker="s", ls="--", color=labplot.PALETTE[k], label="%s pass^k" % name)
ax.set(xlabel="k", ylabel="probability", ylim=(0, 1.02), title="Capability (pass@k) and reliability (pass^k)")
ax.legend(fontsize=7.5)
labplot.save(fig, "lab14_passk")

# robustness
rows = []
rng = np.random.default_rng(1407)
for how in ("none", "lower", "chatter", "typo"):
    oks = []
    for tk in sub:
        q = tk["question"] if how == "none" else E.perturb(tk["question"], how, rng)
        oks.append(run("foodagent", dict(tk, question=q))[1])
    lo, hi = E.bootstrap_ci(oks, 4000, 0.95, np.random.default_rng(1408))
    rows.append((how, np.mean(oks), lo, hi))
    print("foodagent, questions %-8s success %.2f (%.2f to %.2f)" % rows[-1])
print("example with typos:", E.perturb(sub[1]["question"], "typo", np.random.default_rng(1409)))
fig, ax = plt.subplots(figsize=(6.2, 3.0))
ax.bar(range(4), [r[1] for r in rows], color=labplot.PALETTE[0],
       yerr=[[r[1] - r[2] for r in rows], [r[3] - r[1] for r in rows]], capsize=4)
ax.set_xticks(range(4), ["as trained", "lower case", "chatter", "typos"])
ax.set(ylim=(0, 1.05), ylabel="success (60 tasks)", title="The same tasks, reworded")
labplot.save(fig, "lab14_robust")

# the trajectory, not only the outcome
for name in models:
    chk = [E.trajectory_checks(tr, tk) for (tr, _), tk in zip(res[name], tasks)]
    right = [o for _, o in res[name]]
    lucky = sum(o and not c["looked_up"] for o, c in zip(right, chk))
    print("%-15s right %d of 100, %d of them without looking up the product; in all 100: repeated calls %d, side "
          "effects where none were asked %d, over budget %d" % (
              name, sum(right), lucky, sum(not c["no_repeats"] for c in chk),
              sum(not c["no_side_effects"] for c in chk), sum(not c["within_budget"] for c in chk)))
    for (tr, o), c, tk in zip(res[name], chk, tasks):
        if o and not c["looked_up"]:
            looked = [m["content"] for m in tr["messages"] if m["role"] == "assistant"][:-1]
            print("  right without looking up: %s | calls: %s | answer: %s" % (tk["question"], " ".join(looked),
                                                                              tr["answer"]))
            break
