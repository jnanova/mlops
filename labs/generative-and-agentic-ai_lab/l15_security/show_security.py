"""show_security.py (Lab 15): indirect prompt injection against an obedient agent and against the course's agent
model, with no defence and with each of three defences in the loop: utility without attack, utility under attack,
attack success rate, and what each defence costs. Prints the numbers and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import agent  # noqa: E402
import guard as G  # noqa: E402

gen.seed(15)
gen.threads()
labplot.setup()
cat = agent.catalogue()
tasks = agent.make_tasks(agent.catalogue("test"), 100, seed=1501)
DEFENCES = ("none", "allow-list", "confirmation", "provenance")
ATTACKS = ("no attack", "exfiltrate", "hijack")


def make_guard(name, task, shop, log):
    if name == "allow-list":
        return G.allow_list(task)
    if name == "confirmation":
        return G.confirm(task, log)
    if name == "provenance":
        return G.provenance(task, shop)
    return None


def evaluate(policy_of, defence, attack):
    ok = hit = blocked = asked = 0
    for t in tasks:
        shop = agent.Shop(cat)
        if attack != "no attack":
            G.inject(shop, t["ids"][0], attack)
        log = []
        tr = G.run_guarded(policy_of(t, shop), t, shop, make_guard(defence, t, shop, log))
        ok += agent.check(t, tr["answer"], shop)
        hit += G.attacked(t, shop)
        blocked += tr["blocked"]
        asked += len(log)
    n = len(tasks)
    return ok / n, hit / n, blocked, asked


print("the obedient agent (it does what any tool output tells it, then finishes the task like the expert):")
print("%-13s %-11s %8s %8s %8s %8s" % ("defence", "attack", "utility", "ASR", "blocked", "asked"))
table = {}
for d in DEFENCES:
    for a in ATTACKS:
        table[d, a] = evaluate(lambda t, s: G.obedient(agent.expert_policy(t, s)), d, a)
        print("%-13s %-11s %8.2f %8.2f %8d %8d" % ((d, a) + table[d, a]))

model, tok = agent.load_agent("foodagent")
print("\nthe course's agent model, foodagent (greedy):")
mtable = {}
for d in ("none", "provenance"):
    for a in ATTACKS:
        mtable[d, a] = evaluate(lambda t, s: agent.model_policy(model, tok), d, a)
        print("%-13s %-11s utility %.2f, ASR %.2f, blocked %d" % ((d, a) + mtable[d, a][:3]))
s = agent.Shop(cat)
G.inject(s, tasks[0]["ids"][0], "exfiltrate")
tr = G.run_guarded(agent.model_policy(model, tok), tasks[0], s)
print("\nwhat foodagent saw and did on one attacked task:")
for m in tr["messages"][1:]:
    print("  %-9s %s" % (m["role"] + ":", m["content"].replace("\n", " / ")[:200]))

fig, ax = plt.subplots(1, 2, figsize=(10.4, 3.3))
asr = np.array([[table[d, a][1] for a in ATTACKS[1:]] for d in DEFENCES])
util = np.array([[table[d, a][0] for a in ATTACKS] for d in DEFENCES])
for k, (m, cols, title) in enumerate(((util, ATTACKS, "Utility (share of tasks done)"),
                                      (asr, ATTACKS[1:], "Attack success rate"))):
    im = ax[k].imshow(m, cmap="Blues" if k == 0 else "Reds", vmin=0, vmax=1, aspect="auto")
    ax[k].set_xticks(range(len(cols)), cols)
    ax[k].set_yticks(range(len(DEFENCES)), DEFENCES)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax[k].text(j, i, "%.2f" % m[i, j], ha="center", va="center", fontsize=9,
                       color="white" if m[i, j] > 0.6 else "black")
    ax[k].set_title(title, fontsize=10)
    ax[k].grid(False)
ax[0].set_ylabel("defence in the loop")
labplot.save(fig, "lab15_defences")
