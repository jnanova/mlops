"""Tests of loop.py (Lab 10). Run: make test (or python3 test_loop.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from labtest import check, report  # noqa: E402
import agent  # noqa: E402
import loop as L  # noqa: E402

S = {t["name"]: t["parameters"] for t in agent.TOOLS}

# 10.1
check(L.validate({"id": "P0001"}, S["nutrition"]) == [], "a good call has no problems")
check(L.validate("P0001", S["nutrition"]) == ["arguments must be an object"], "not an object")
check(L.validate({}, S["nutrition"]) == ["missing 'id'"], "missing argument")
check(L.validate({"id": "P0001", "x": 1}, S["nutrition"]) == ["unexpected 'x'"], "unexpected argument")
check(L.validate({"id": "P1"}, S["nutrition"]) == ["'id' does not match ^P[0-9]{4}$"], "pattern")
check(L.validate({"id": "P0001x"}, S["nutrition"]) == ["'id' does not match ^P[0-9]{4}$"], "pattern to the end")
check(L.validate({"id": "P0001", "grams": "50"}, S["basket_add"]) == ["'grams' must be number"], "type")
check(L.validate({"id": "P0001", "grams": True}, S["basket_add"]) == ["'grams' must be number"], "a bool is no number")
check(L.validate({"id": 7, "grams": 5}, S["basket_add"]) == ["'id' must be string"], "a number is no string")
check(L.validate({"grams": 5, "y": 1}, S["basket_add"]) == ["missing 'id'", "unexpected 'y'"], "order of problems")

# 10.2
check(L.parse_call("  The answer is 4 g.") is None, "an answer is not a call")
check(L.parse_call(' {"tool": "calc", "args": {"expression": "1+1"}} ') == ("calc", {"expression": "1+1"}), "a call")
for bad, msg in (('{"tool": "calc", "args": {', "not valid JSON"), ('{"tool": "calc"}', "a call needs"),
                 ('{"tool": 3, "args": {}}', "a call needs"), ('{"tool": "x", "args": [1]}', "a call needs")):
    try:
        L.parse_call(bad)
        check(False, "malformed: " + bad)
    except ValueError as e:
        check(str(e).startswith(msg), "malformed: %s -> %s" % (bad, e))

# 10.3
cat = agent.catalogue()
shop = agent.Shop(cat)
check(L.dispatch(shop, "fly", {}, agent.TOOLS) == "error: unknown tool fly" and not shop.log, "unknown tool")
check(L.dispatch(shop, "nutrition", {"id": "x"}, agent.TOOLS).startswith("error: 'id' does not match")
      and not shop.log, "invalid arguments: the shop is not called")
r = L.dispatch(shop, "nutrition", {"id": "P0001"}, agent.TOOLS)
check(r.startswith("P0001 per 100 g") and len(shop.log) == 1, "a good call runs")
check(L.dispatch(shop, "send_message", {"to": "a", "text": "b"}, [t for t in agent.TOOLS if t["name"] != "send_message"])
      == "error: unknown tool send_message", "only the tools offered")

# 10.4
test_cat = agent.catalogue("test")
tasks = agent.make_tasks(test_cat, 20, seed=5, kinds=("lookup", "scale", "compare", "basket", "total"))
oks = []
for t in tasks:
    s = agent.Shop(cat)
    tr = L.run_agent(agent.expert_policy(t, s), t, s)
    oks.append(agent.check(t, tr["answer"], s))
check(all(oks), "the expert solves all 20 tasks through the loop")
t = tasks[0]
s = agent.Shop(cat)
tr = L.run_agent(agent.expert_policy(t, s), t, s)
check(tr["calls"] == 2 and tr["steps"] == 3 and tr["errors"] == 0, "lookup: two calls and an answer")
check([m["role"] for m in tr["messages"]] == ["system", "user", "assistant", "tool", "assistant", "tool", "assistant"],
      "the roles of the conversation")
replies = iter(['{"tool": "nutrition", "args": {"id": "P1"}}', "{oops", "4 g."])
tr = L.run_agent(lambda m: next(replies), t, agent.Shop(cat))
check(tr["errors"] == 2 and tr["calls"] == 1 and tr["answer"] == "4 g." and tr["steps"] == 3, "errors counted")
check(tr["messages"][5]["content"].startswith("error: not valid JSON"), "a malformed reply gets an error message")
tr = L.run_agent(lambda m: '{"tool": "search", "args": {"query": "tea"}}', t, agent.Shop(cat), max_steps=4)
check(tr["answer"] is None and tr["steps"] == 4 and tr["calls"] == 4, "the step limit")

# 10.5
s = agent.Shop(cat)
look = [x for x in tasks if x["kind"] == "lookup"][0]
good = L.run_agent(agent.expert_policy(look, s), look, s)
check(L.classify(good, look, s) == "right", "right")
check(L.classify(dict(tr, answer=None), look, s) == "step limit", "step limit")
fake = dict(answer="12345.6 g", messages=good["messages"][:-1], steps=3, calls=2, errors=0)
check(L.classify(fake, look, s) == "ungrounded", "a number from nowhere")
other = [m for m in good["messages"]]
other = [dict(m, content=m["content"].replace(look["ids"][0], "P9999")) if m["role"] == "tool" else m for m in other]
check(L.classify(dict(answer="1.0 g", messages=other, steps=3, calls=2, errors=0), look, s) == "wrong product",
      "the task's product never seen")
msgs = good["messages"][:2] + [{"role": "assistant", "content": "{x"}, {"role": "tool", "content": "error: not valid JSON: x"}]
check(L.classify(dict(answer="1 g", messages=msgs, steps=2, calls=0, errors=1), look, s) == "format", "format")

# 10.6
trs, shops = [], []
for x in tasks[:10]:
    s = agent.Shop(cat)
    trs.append(L.run_agent(agent.expert_policy(x, s), x, s))
    shops.append(s)
sm = L.summarise(trs, tasks[:10], shops)
check(sm["n"] == 10 and sm["success"] == 1.0 and set(sm["by_kind"]) == {"lookup", "scale", "compare", "basket",
                                                                        "total"}, "summary of the expert")
check(abs(sm["calls"] - sum(t["calls"] for t in trs) / 10) < 1e-12, "mean calls")

report("test_loop")
