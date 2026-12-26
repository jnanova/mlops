"""show_mcp.py (Lab 13): the shop's MCP server in use: one exchange shown in full, the agent working through the
server against working in process, the cost of a call over the pipe, and an orchestrator that gives the two halves
of a "total" task to worker agents. Prints the numbers and saves the chart in out/."""
import json
import os
import sys
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

import gen  # noqa: E402
import labplot  # noqa: E402
import agent  # noqa: E402
import mcpshop as M  # noqa: E402

gen.seed(13)
gen.threads()
labplot.setup()
cat = agent.catalogue()
test = agent.catalogue("test")

cl = M.Client([sys.executable, os.path.join(HERE, "shop_server.py")])
params = {"name": "nutrition", "arguments": {"id": "P0001"}}
print("a request (the client's first, so id 1):\n" + json.dumps(M.request("tools/call", params, 1), indent=1))
print("its response:\n" + json.dumps(cl.send("tools/call", params), indent=1))
d = cl.discover()
print("\nserver/discover: versions %s, capabilities %s" % (d["supportedVersions"], d["capabilities"]))
tools = cl.list_tools()
print("tools/list: %s (cache for %d s, %s)" % ([t["name"] for t in tools], 60, "public"))

model, tok = agent.load_agent("foodagent")
tasks = agent.make_tasks(test, 40, seed=1301)
rows = []
for where in ("in process", "over MCP"):
    ok, calls = 0, 0
    with gen.Timer() as tm:
        for t in tasks:
            shop = M.RemoteShop(cl, cat) if where == "over MCP" else agent.Shop(cat)
            tr = agent.run_agent(agent.model_policy(model, tok), t, shop)
            if where == "in process" or t["kind"] != "basket":
                ok += agent.check(t, tr["answer"], shop if where == "in process" else agent.Shop(cat))
            else:                     # the basket is in the server's process: judge by the calls the agent made
                adds = [(a["id"], float(a["grams"])) for name, a, out in shop.log if name == "basket_add"
                        and out.startswith("added")]
                ok += adds == [(t["ids"][0], float(t["grams"]))]
            calls += tr["calls"]
    rows.append((where, ok / len(tasks), calls, tm.seconds))
    print("%-10s success %.2f, %d calls, %.0f s" % rows[-1])
n = 300
t0 = time.perf_counter()
for i in range(n):
    cl.call("nutrition", {"id": "P%04d" % (1 + i % 100)})
t_mcp = (time.perf_counter() - t0) / n
shop = agent.Shop(cat)
t0 = time.perf_counter()
for i in range(n):
    shop.call("nutrition", {"id": "P%04d" % (1 + i % 100)})
t_local = (time.perf_counter() - t0) / n
print("one nutrition call: %.3f ms in process, %.3f ms over the stdio pipe" % (1000 * t_local, 1000 * t_mcp))
cl.close()

# an orchestrator and its workers
totals = agent.make_tasks(test, 30, seed=1302, kinds=("total",))
orch = M.Orchestrator(lambda: agent.model_policy(model, tok))
alone = both = 0
steps_alone, steps_orch = [], []
workers_right, both_workers_right = 0, 0


def worker_right(t, k, answer):
    """Is worker k's answer (a "scale" answer for product k of the total task) the right number?"""
    v = getattr(cat_by_id[t["ids"][k]], t["nutrient"]) * t["grams"][k] / 100
    x = re.search(r"-?\d+(?:\.\d+)?", (answer or "").replace(",", ""))
    return bool(x) and abs(float(x.group(0)) - v) <= (1.0 if t["nutrient"] == "energy" else 0.011)


cat_by_id = {r.id: r for r in cat.itertuples(index=False)}
for t in totals:
    shop = agent.Shop(cat)
    tr = agent.run_agent(agent.model_policy(model, tok), t, shop)
    alone += agent.check(t, tr["answer"], shop)
    steps_alone.append(tr["steps"])
    shop = agent.Shop(cat)
    r = orch.run(t, shop)
    both += agent.check(t, r["answer"], shop)
    steps_orch.append(sum(w[1]["steps"] for w in r["workers"]))
    oks = [worker_right(t, k, w[1]["answer"]) for k, w in enumerate(r["workers"])]
    workers_right += sum(oks)
    both_workers_right += len(oks) == 2 and all(oks)
print("\n'total' tasks (two products; not in the agent's training): agent alone %.2f, orchestrator with two "
      "workers %.2f; replies per task %.1f and %.1f" % (alone / len(totals), both / len(totals),
                                                        np.mean(steps_alone), np.mean(steps_orch)))
print("the workers' answers: %d of %d right (%.2f); both workers right on %d tasks, the orchestrator on %d" % (
    workers_right, 2 * len(totals), workers_right / (2 * len(totals)), both_workers_right, both))
r = orch.run(totals[0], agent.Shop(cat))
print("the orchestrator's sub-questions:", [w[0] for w in r["workers"]], "->", r["answer"])

fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.0))
ax[0].bar([0, 1], [rows[0][1], rows[1][1]], color=[labplot.PALETTE[0], labplot.PALETTE[1]])
ax[0].set_xticks([0, 1], ["tools in process", "tools over MCP"])
ax[0].set(ylim=(0, 1.05), ylabel="success (40 tasks)", title="Same tools, same agent")
ax[1].bar([0, 1], [alone / len(totals), both / len(totals)], color=[labplot.PALETTE[2], labplot.PALETTE[3]])
ax[1].set_xticks([0, 1], ["agent alone", "orchestrator\n+ two workers"])
ax[1].set(ylim=(0, 1.05), ylabel="success (30 'total' tasks)", title="Splitting a task it was not trained on")
labplot.save(fig, "lab13_mcp")
