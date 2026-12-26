"""show_rft.py (Lab 12): one round of rejection-sampling fine-tuning of foodagent on questions in wordings it was
not trained on: attempts at 120 training tasks, the right ones kept, rationalised attempts for the tasks it never
solved, a fine-tuned copy for each set of conversations, and the measures before and after, on new wordings and on
the training wording, against fine-tuning on the expert's conversations for the same tasks. Prints the numbers and
saves the chart in out/."""
import copy
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import agent  # noqa: E402
import rft as R  # noqa: E402

gen.seed(12)
gen.threads()
labplot.setup()
cat = agent.catalogue()
by_id = {r.id: r for r in cat.itertuples(index=False)}
KINDS = ("lookup", "scale", "compare", "basket")


def reworded(tasks):
    return [R.reword(t, by_id, i % 2) for i, t in enumerate(tasks)]


evals = reworded(agent.make_tasks(agent.catalogue("test"), 60, seed=1201, kinds=KINDS))     # new wordings
known = agent.make_tasks(agent.catalogue("test"), 40, seed=1207, kinds=KINDS)               # the training wording
train = reworded(agent.make_tasks(agent.catalogue("train"), 120, seed=1202, kinds=KINDS))
probe = evals[:30]
T, N = 0.8, 4


def greedy(model, tok, tasks):
    ok = []
    for t in tasks:
        shop = agent.Shop(cat)
        tr = agent.run_agent(agent.model_policy(model, tok), t, shop)
        ok.append(agent.check(t, tr["answer"], shop))
    return np.array(ok, dtype=float)


def passk(model, tok):
    s = R.sample(model, tok, probe, N, T, torch.Generator().manual_seed(1203), cat)
    c = [sum(ok for _, ok in runs) for runs in s]
    return [np.mean([R.pass_at_k(N, ci, k) for ci in c]) for k in range(1, N + 1)]


def by_kind(ok, tasks):
    return ", ".join("%s %.2f" % (k, ok[[t["kind"] == k for t in tasks]].mean()) for k in KINDS)


def measure(name, model, tok, note=""):
    new, old, pk = greedy(model, tok, evals), greedy(model, tok, known), passk(model, tok)
    print("%-26s%s new wordings %.2f (%s); training wording %.2f; pass@1 %.2f, pass@%d %.2f" % (
        name, note, new.mean(), by_kind(new, evals), old.mean(), pk[0], N, pk[-1]))
    return name, new, old, pk


model, tok = agent.load_agent("foodagent")
print("example: %s  (trained on: %s)" % (train[1]["question"], train[1]["hint"]))
with gen.Timer() as tm:
    rows = [measure("foodagent", model, tok)]
print("(%.0f s)" % tm.seconds)

with gen.Timer() as tm:
    samples = R.sample(model, tok, train, 4, T, torch.Generator().manual_seed(1204), cat)
kept = R.select(samples)
solved = [any(ok for _, ok in runs) for runs in samples]
print("\nsampling: 4 attempts at each of %d training tasks (%.0f s); right attempts %d of %d; tasks with one "
      "or more right %d; kept (right, no errors, shortest) %d" % (
          len(train), tm.seconds, sum(ok for runs in samples for _, ok in runs), 4 * len(train), sum(solved),
          len(kept)))
with gen.Timer() as tm:
    extra = [R.rationalise(model, tok, t, T, torch.Generator().manual_seed(1205 + i), cat)
             for i, (t, s) in enumerate(zip(train, solved)) if not s]
extra = [m for m in extra if m is not None]
print("rationalisation: %d of %d unsolved tasks solved with the hint (%.0f s)\n" % (
    len(extra), len(solved) - sum(solved), tm.seconds))

for name, convs in (("+ RFT", kept), ("+ RFT and rationalisation", kept + extra),
                    ("+ expert conversations", [agent.expert_messages(t, agent.Shop(cat)) for t in train])):
    m = copy.deepcopy(model)
    with gen.Timer() as tm:
        losses = R.finetune(m, tok, convs, epochs=2, lr=3e-4, batch=16, seed=1206)
    rows.append(measure(name, m, tok, " %3d conversations, loss %.3f -> %.3f (%.0f s):" % (
        len(convs), losses[0], losses[-1], tm.seconds)))

fig, ax = plt.subplots(1, 2, figsize=(10.4, 3.4), gridspec_kw={"width_ratios": [1.3, 1]})
y = np.arange(len(rows))
ax[0].barh(y - 0.19, [r[1].mean() for r in rows], 0.38, color=labplot.PALETTE[0], label="new wordings (60 tasks)")
ax[0].barh(y + 0.19, [r[2].mean() for r in rows], 0.38, color=labplot.PALETTE[1],
           label="training wording (40 tasks)")
ax[0].set_yticks(y, [r[0].replace("+ RFT and", "+ RFT and\n") for r in rows], fontsize=8)
ax[0].invert_yaxis()
ax[0].set(xlim=(0, 1), xlabel="greedy success", title="One round of training")
ax[0].legend(fontsize=7.5, loc="lower right")
for k, r in enumerate(rows):
    ax[1].plot(range(1, N + 1), r[3], marker="o", color=labplot.PALETTE[k], label=r[0])
ax[1].set(xlabel="k", ylabel="pass@k (30 tasks, new wordings)", ylim=(0, 1.02), xticks=range(1, N + 1),
          title="pass@k at temperature %.1f" % T)
ax[1].legend(fontsize=7.5)
labplot.save(fig, "lab12_rft")
