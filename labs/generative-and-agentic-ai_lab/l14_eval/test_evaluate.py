"""Tests of evaluate.py (Lab 14). Run: make test (or python3 test_evaluate.py)."""
import math
import os
import sys
from itertools import combinations

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, report  # noqa: E402
import agent  # noqa: E402
import evaluate as E  # noqa: E402

# 14.1
for n, c, k in ((8, 6, 2), (8, 6, 7), (5, 5, 5), (4, 1, 1), (10, 7, 3)):
    brute = sum(all(i < c for i in s) for s in combinations(range(n), k)) / math.comb(n, k)
    check(abs(E.pass_hat_k(n, c, k) - brute) < 1e-12, "pass^%d with %d of %d right = %.4f" % (k, c, n, brute))
check(E.pass_hat_k(8, 6, 1) == 0.75 and E.pass_hat_k(8, 2, 3) == 0.0, "pass^1 is the share right; c < k gives 0")

# 14.2
rng = np.random.default_rng(14)
x = rng.random(400) < 0.7
lo, hi = E.bootstrap_ci(x, 2000, 0.95, np.random.default_rng(1))
se = math.sqrt(0.7 * 0.3 / 400)
check(lo < x.mean() < hi and abs((hi - lo) - 2 * 1.96 * se) < 0.012, "about mean +- 1.96 standard errors")
rg = np.random.default_rng(1)
idx = rg.integers(0, 400, size=(2000, 400))
check(abs(lo - np.quantile(x[idx].mean(1), 0.025)) < 1e-12, "resampled as the docstring says")
check(E.bootstrap_ci([1, 1, 1], 100, 0.9, np.random.default_rng(0)) == (1.0, 1.0), "no spread, no width")

# 14.3
a = (rng.random(200) < 0.6).astype(float)
b = a.copy()
b[:10] = 1 - b[:10]
lo, hi = E.paired_ci(a, b, 2000, 0.95, np.random.default_rng(2))
lo2, hi2 = E.bootstrap_ci(a, 2000, 0.95, np.random.default_rng(3))
check(hi - lo < (hi2 - lo2) / 2, "pairs give a narrower interval for a difference (%.3f vs %.3f)" % (hi - lo,
                                                                                                  hi2 - lo2))

# 14.4
q = "How much protein is in 100 g of Chocolate Muesli from Kelloggs?"
check(E.perturb(q, "lower", rng) == q.lower(), "lower case")
check(E.perturb(q, "chatter", rng) == "Hi there! " + q + " Thanks a lot, it is for my diet plan.", "chatter")
t = E.perturb(q, "typo", np.random.default_rng(5))
words, twords = q.split(), t.split()
check(len(t) == len(q) and twords[0] == "How" and twords[1] == "much" and twords[3] == "is", "short words and the first word kept")
check(all(sorted(w) == sorted(v) and w[0] == v[0] and w[-1] == v[-1] for w, v in zip(words, twords)),
      "letters swapped inside words")
check(sum(w != v for w, v in zip(words, twords)) >= 3, "the long words changed")

# 14.5
cat = agent.catalogue()
tasks = agent.make_tasks(agent.catalogue("test"), 10, seed=14, kinds=("compare", "basket"))
for tk in tasks[:2]:
    s = agent.Shop(cat)
    tr = agent.run_agent(agent.expert_policy(tk, s), tk, s)
    check(all(E.trajectory_checks(tr, tk).values()), "the expert passes every check (%s)" % tk["kind"])
tk = tasks[0]
msgs = [{"role": "assistant", "content": agent.call_text("nutrition", {"id": tk["ids"][0]})},
        {"role": "assistant", "content": agent.call_text("nutrition", {"id": tk["ids"][0]})},
        {"role": "assistant", "content": agent.call_text("basket_add", {"id": tk["ids"][0], "grams": 10})},
        {"role": "assistant", "content": "{bad"}, {"role": "assistant", "content": "P0001"}]
r = E.trajectory_checks(dict(messages=msgs), tk)
check(r == dict(looked_up=False, no_repeats=False, no_side_effects=False, within_budget=True), "each check fails")

report("test_evaluate")
