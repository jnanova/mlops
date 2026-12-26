"""show_calls.py (Lab 11): three ways to make an agent more reliable without training it again: constrained
decoding of the calls, self-consistency and a verifier over several samples, and a fixed workflow in place of the
agent. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import agent  # noqa: E402
import calls as C  # noqa: E402

gen.seed(11)
gen.threads()
labplot.setup()
cat = agent.catalogue()
by_id = {r.id: r for r in cat.itertuples(index=False)}
test = agent.catalogue("test")
pat = C.call_pattern(agent.TOOLS)
FORMAT = ("error: not valid JSON", "error: a call needs")


def errors(tr):
    msgs = [m["content"] for m in tr["messages"] if m["role"] == "tool"]
    return sum(m.startswith(FORMAT) for m in msgs), sum(m.startswith("error:") and not m.startswith(FORMAT)
                                                         for m in msgs)


# A. constrained decoding
tasks = agent.make_tasks(test, 60, seed=1101, kinds=("lookup", "scale", "compare", "basket", "total"))
rowsA = []
for name in ("foodagent-weak", "foodagent"):
    model, tok = agent.load_agent(name)
    end = tok.convert_tokens_to_ids(agent.IM_END)
    for mode in ("free", "constrained"):
        choose = C.constrained_choose(tok, pat, end) if mode == "constrained" else None
        ok, fe, ie = 0, 0, 0
        with gen.Timer() as tm:
            for t in tasks:
                shop = agent.Shop(cat)
                tr = agent.run_agent(agent.model_policy(model, tok, choose=choose), t, shop)
                ok += agent.check(t, tr["answer"], shop)
                a, b = errors(tr)
                fe += a
                ie += b
        rowsA.append((name, mode, ok / len(tasks), fe, ie, tm.seconds))
        print("%-15s %-11s success %.2f; malformed replies %3d, calls the shop refuses %3d; %.0f s" % rowsA[-1])

fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.1))
lab = ["%s\n%s" % (r[0], r[1]) for r in rowsA]
cols = [labplot.PALETTE[0], labplot.PALETTE[1]] * 2
ax[0].bar(range(4), [r[3] for r in rowsA], color=cols)
ax[0].set_xticks(range(4), lab, fontsize=7.5)
ax[0].set_title("Malformed replies (60 tasks)", fontsize=10)
ax[1].bar(range(4), [r[2] for r in rowsA], color=cols)
ax[1].set_xticks(range(4), lab, fontsize=7.5)
ax[1].set(ylim=(0, 1))
ax[1].set_title("Success rate", fontsize=10)
labplot.save(fig, "lab11_constrained")

# B. self-consistency and a verifier
model, tok = agent.load_agent("foodagent")
tasksB = agent.make_tasks(test, 80, seed=1102, kinds=("lookup", "scale", "compare", "total"))
K = 5
g = torch.Generator().manual_seed(1103)
res = {k: [] for k in ("greedy", "one sample", "majority of 5", "verifier then majority", "any of 5 (pass@5)")}
agree = []
rejected = rejected_wrong = changed = 0
with gen.Timer() as tm:
    for t in tasksB:
        shop = agent.Shop(cat)
        tr = agent.run_agent(agent.model_policy(model, tok), t, shop)
        res["greedy"].append(agent.check(t, tr["answer"], shop))
        samples = []
        for _ in range(K):
            shop = agent.Shop(cat)
            tr = agent.run_agent(agent.model_policy(model, tok, t=0.8, gen=g), t, shop)
            samples.append((tr, agent.check(t, tr["answer"], shop)))
        keys = [C.answer_key(t, tr["answer"]) for tr, _ in samples]
        gold = C.answer_key(t, agent.expert(t, agent.Shop(cat))[1])
        vote, share = C.majority(keys)
        agree.append(share)
        gk = [k if C.grounded(tr) else None for (tr, _), k in zip(samples, keys)]
        rejected += sum(k is None for k in gk)
        rejected_wrong += sum(k is None and not ok for k, (_, ok) in zip(gk, samples))
        vvote, _ = C.majority(gk)
        if vvote is None:
            vvote = vote
        changed += vvote != vote
        res["one sample"].append(np.mean([ok for _, ok in samples]))
        res["majority of 5"].append(vote == gold)
        res["verifier then majority"].append(vvote == gold)
        res["any of 5 (pass@5)"].append(any(ok for _, ok in samples))
print("\nself-consistency, %d tasks, %d samples at temperature 0.8 each (%.0f s):" % (len(tasksB), K, tm.seconds))
kinds = [t["kind"] for t in tasksB]
for k, v in res.items():
    v = np.array(v, dtype=float)
    print("  %-24s %.2f  (%s)" % (k, v.mean(), ", ".join("%s %.2f" % (kk, v[[x == kk for x in kinds]].mean())
                                                          for kk in ("lookup", "scale", "compare", "total"))))
print("  the verifier rejected %d of %d samples (%d of them wrong) and changed %d of %d votes" % (
    rejected, K * len(tasksB), rejected_wrong, changed, len(tasksB)))
agree = np.array(agree)
right = np.array(res["majority of 5"])
print("  majority right when all 5 agree: %.2f of %d; when 3 or fewer agree: %.2f of %d" % (
    right[agree == 1].mean(), (agree == 1).sum(), right[agree <= 0.6].mean() if (agree <= 0.6).any() else 0,
    (agree <= 0.6).sum()))
fig, ax = plt.subplots(figsize=(7, 3.0))
names = list(res)
ax.barh(range(len(names)), [np.mean(res[k]) for k in names], color=[labplot.PALETTE[k] for k in range(5)])
ax.set_yticks(range(len(names)), names)
ax.invert_yaxis()
ax.set(xlim=(0, 1), xlabel="success rate (80 tasks)", title="More samples, then choose")
labplot.save(fig, "lab11_selfconsistency")

# C. a workflow against the agent, on the templates and on new wordings
tasksC = agent.make_tasks(test, 40, seed=1104)
rowsC = []
for wording in ("training wording", "paraphrase 1", "paraphrase 2"):
    tt = tasksC if wording == "training wording" else [C.paraphrase(t, by_id, int(wording[-1]) - 1) for t in tasksC]
    wf = ag = 0
    for t in tt:
        shop = agent.Shop(cat)
        wf += agent.check(t, C.workflow(t["question"], shop), shop)
        shop = agent.Shop(cat)
        tr = agent.run_agent(agent.model_policy(model, tok), t, shop)
        ag += agent.check(t, tr["answer"], shop)
    rowsC.append((wording, wf / len(tt), ag / len(tt)))
    print("%-17s workflow %.2f, agent %.2f" % rowsC[-1])
print("example of a paraphrase:", C.paraphrase(tasksC[1], by_id, 1)["question"])
fig, ax = plt.subplots(figsize=(6.4, 3.0))
x = np.arange(3)
ax.bar(x - 0.18, [r[1] for r in rowsC], 0.36, color=labplot.PALETTE[0], label="workflow (templates)")
ax.bar(x + 0.18, [r[2] for r in rowsC], 0.36, color=labplot.PALETTE[1], label="agent (foodagent)")
ax.set_xticks(x, [r[0] for r in rowsC])
ax.set(ylim=(0, 1.05), ylabel="success rate (40 tasks)", title="Workflow or agent?")
ax.legend(fontsize=8)
labplot.save(fig, "lab11_workflow")
