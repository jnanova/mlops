"""show_loop.py (Lab 10): the loop of loop.py run with three policies (the scripted expert, the course's agent
model foodagent, and foodagent-weak, trained on about a quarter as much) on 100 tasks about products the models never
saw: success per kind of task, how they fail, and what a task costs in tokens. Prints the numbers, one
conversation, and saves the charts in out/."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import agent  # noqa: E402
import loop as L  # noqa: E402

gen.seed(10)
gen.threads()
labplot.setup()
cat = agent.catalogue()
KINDS = ("lookup", "scale", "compare", "basket", "total")
tasks = agent.make_tasks(agent.catalogue("test"), 100, seed=1001, kinds=KINDS)
CLASSES = ["right", "step limit", "format", "invalid call", "wrong product", "ungrounded", "wrong"]


def counted(policy):
    g = policy.generator
    use = {"prompt": 0, "new": 0, "replies": 0}

    def p(msgs):
        out = policy(msgs)
        use["prompt"] += g.prompt_tokens
        use["new"] += g.new_tokens
        use["replies"] += 1
        return out
    return p, use


results = {}
for name in ("expert", "foodagent", "foodagent-weak"):
    trajs, shops, costs = [], [], []
    if name != "expert":
        model, tok = agent.load_agent(name)
    with gen.Timer() as tm:
        for t in tasks:
            shop = agent.Shop(cat)
            if name == "expert":
                tr = L.run_agent(agent.expert_policy(t, shop), t, shop)
                use = None
            else:
                pol, use = counted(agent.model_policy(model, tok))
                tr = L.run_agent(pol, t, shop)
            trajs.append(tr)
            shops.append(shop)
            costs.append(use)
    sm = L.summarise(trajs, tasks, shops)
    cls = [L.classify(tr, t, s) for tr, t, s in zip(trajs, tasks, shops)]
    results[name] = (trajs, shops, costs, sm, cls)
    print("%-15s success %.2f (%s); mean steps %.2f, calls %.2f, errors %.2f; %.0f s" % (
        name, sm["success"], ", ".join("%s %.2f" % (k, sm["by_kind"][k]) for k in KINDS), sm["steps"], sm["calls"],
        sm["errors"], tm.seconds))
    print("%15s failures: %s" % ("", ", ".join("%s %d" % (c, cls.count(c)) for c in CLASSES[1:] if c in cls)))

trajs, shops, costs, sm, cls = results["foodagent"]
pt = np.array([c["prompt"] for c in costs])
nt = np.array([c["new"] for c in costs])
print("\nfoodagent tokens per task: read %.0f (prompts, mean), written %.0f; per reply %.0f read" % (
    pt.mean(), nt.mean(), pt.sum() / sum(c["replies"] for c in costs)))
i = next(k for k, t in enumerate(tasks) if t["kind"] == "scale" and cls[k] == "right")
print("\none conversation of foodagent (task %s):" % tasks[i]["id"])
for m in trajs[i]["messages"][1:]:
    print("  %-9s %s" % (m["role"] + ":", m["content"].replace("\n", " / ")))
j = next((k for k, t in enumerate(tasks) if t["kind"] == "total" and cls[k] != "right"), None)
if j is not None:
    print("\na task of a kind it was not trained on (%s, %s):" % (tasks[j]["id"], cls[j]))
    for m in trajs[j]["messages"][1:]:
        print("  %-9s %s" % (m["role"] + ":", m["content"].replace("\n", " / ")))

fig, ax = plt.subplots(figsize=(7.5, 3.2))
w = 0.26
for k, name in enumerate(results):
    sm = results[name][3]
    ax.bar(np.arange(5) + (k - 1) * w, [sm["by_kind"][x] for x in KINDS], w, color=labplot.PALETTE[k], label=name)
ax.set_xticks(range(5), KINDS)
ax.set(ylabel="success rate", ylim=(0, 1.05), title="Success by kind of task (20 tasks each)")
ax.legend(fontsize=8, loc="lower left")
labplot.save(fig, "lab10_success")

fig, ax = plt.subplots(figsize=(7.5, 3.0))
colors = ["#4C9A5F"] + [labplot.PALETTE[k] for k in range(1, 7)]
for k, name in enumerate(("foodagent", "foodagent-weak")):
    c = results[name][4]
    left = 0
    for ci, cl in enumerate(CLASSES):
        n = c.count(cl)
        if n:
            ax.barh(k, n, left=left, color=colors[ci], label=cl if k == 0 or cl not in results["foodagent"][4] else
                    None)
            left += n
ax.set_yticks([0, 1], ["foodagent", "foodagent-weak"])
ax.set(xlabel="tasks (of 100)", title="How each trajectory ended")
handles, labels = ax.get_legend_handles_labels()
uniq = dict(zip(labels, handles))
ax.legend(uniq.values(), uniq.keys(), fontsize=7.5, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.28))
labplot.save(fig, "lab10_failures")

fig, ax = plt.subplots(figsize=(6, 3.0))
steps = [len([m for m in tr["messages"] if m["role"] == "assistant"]) for tr in trajs]
ax.scatter(steps + np.random.default_rng(0).uniform(-0.15, 0.15, len(steps)), pt, s=12, color=labplot.PALETTE[0])
ax.set(xlabel="replies in the task", ylabel="prompt tokens read in all", title="Every reply rereads the conversation")
labplot.save(fig, "lab10_tokens")
