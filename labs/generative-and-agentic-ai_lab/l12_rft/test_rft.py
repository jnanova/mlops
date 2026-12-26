"""Tests of rft.py (Lab 12). Run: make test (or python3 test_rft.py)."""
import math
import os
import sys
from itertools import combinations

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import agent  # noqa: E402
import gen  # noqa: E402
import rft as R  # noqa: E402

gen.seed(12)
gen.threads(1)

# 12.1
for n, c, k in ((5, 2, 1), (5, 2, 2), (6, 1, 3), (8, 0, 2), (4, 4, 1), (10, 3, 8)):
    brute = sum(any(i < c for i in s) for s in combinations(range(n), k)) / math.comb(n, k)
    check(abs(R.pass_at_k(n, c, k) - brute) < 1e-12, "pass@%d with %d of %d right = %.4f" % (k, c, n, brute))
check(abs(R.pass_at_k(200, 7, 1) - 7 / 200) < 1e-12, "pass@1 is the share right")
check(R.pass_at_k(1000, 500, 50) > 0.999999, "no overflow for big n")

# 12.2 and 12.3, with a scripted "model": agent.model_policy is replaced by one that returns the model itself
cat = agent.catalogue()
tasks = agent.make_tasks(agent.catalogue("test"), 3, seed=12, kinds=("lookup",))
real_policy = agent.model_policy
calls_made = []


def fake_policy(model, tok, t=0.0, gen=None, **kw):
    calls_made.append(t)
    return model(t)


def scripted(t):                                      # attempts alternate: right in 3 steps, wrong, right in 4
    state = {"n": len(calls_made) - 1}
    task = scripted.task
    shop = agent.Shop(cat)
    plan, ans = agent.expert(task, shop)
    k = state["n"] % 3
    replies = [agent.call_text(*c) for c in plan] + [ans]
    if k == 1:
        replies = ["I think it is 1234.5 g."]
    if k == 2:
        replies = [agent.call_text("search", {"query": "x"})] + replies
    it = iter(replies)
    return lambda msgs: next(it)


agent.model_policy = fake_policy
samples = []
for t in tasks:
    scripted.task = t
    samples += R.sample(scripted, None, [t], 3, 0.7, None, cat)
agent.model_policy = real_policy
check(len(samples) == 3 and all(len(s) == 3 for s in samples), "k attempts for every task")
check([ok for _, ok in samples[0]] == [True, False, True], "each attempt checked")
check(set(calls_made) == {0.7}, "sampled at the temperature given")
kept = R.select(samples)
check(len(kept) == 3, "one kept per task")
check(all(len([m for m in k if m["role"] == "assistant"]) == 3 for k in kept), "the shortest right attempt is kept")
bad = [[(dict(samples[0][0][0], messages=samples[0][0][0]["messages"][:3] + [
    {"role": "tool", "content": "error: unknown tool x"}] + samples[0][0][0]["messages"][3:]), True)]]
check(R.select(bad) == [], "an attempt with an error is not kept")

# 12.4
by_id = {r.id: r for r in cat.itertuples(index=False)}
t0 = R.reword(tasks[0], by_id, 1)
check(t0["hint"] == tasks[0]["question"] and t0["question"] != t0["hint"], "reword keeps the training wording")
seen = []


def hinted_model(t):
    def pol(msgs):
        seen.append(msgs[1]["content"])
        if msgs[1]["content"] != t0["hint"]:
            return "no idea"
        n = len([m for m in msgs if m["role"] == "assistant"])
        plan, ans = agent.expert(t0, agent.Shop(cat))
        return agent.call_text(*plan[n]) if n < len(plan) else ans
    return pol


agent.model_policy = fake_policy
msgs = R.rationalise(hinted_model, None, t0, 0.7, None, cat)
agent.model_policy = real_policy
check(msgs is not None and seen[0] == t0["hint"], "the attempt is made with the hint")
check(msgs[1]["content"] == t0["question"], "the kept conversation has the task's own question")


def never(t):
    return lambda msgs: "no idea"


agent.model_policy = fake_policy
check(R.rationalise(never, None, t0, 0.7, None, cat) is None, "None when no attempt is right")
agent.model_policy = real_policy

# 12.5
model, tok = agent.load_agent("foodgpt-chat")
convs = [agent.expert_messages(t, agent.Shop(cat)) for t in tasks]
ids, lab = R.encode(tok, convs[0])
check(len(ids) == len(lab) and sum(x != -100 for x in lab) < len(lab) / 2, "loss on the assistant turns only")
with torch.no_grad():
    before = model(input_ids=torch.tensor([ids]), labels=torch.tensor([lab])).loss.item()
losses = R.finetune(model, tok, convs, epochs=4, lr=1e-3, batch=2, seed=0)
with torch.no_grad():
    after = model(input_ids=torch.tensor([ids]), labels=torch.tensor([lab])).loss.item()
check(len(losses) == 8 and not model.training, "2 batches a epoch, 4 epochs; eval mode after")
check(after < before * 0.7, "the loss on a training conversation falls (%.3f -> %.3f)" % (before, after))

report("test_rft")
