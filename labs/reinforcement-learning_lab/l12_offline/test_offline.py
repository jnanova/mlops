"""Tests of offline.py (Lab 12). Run: make test (or python3 test_offline.py). About half a minute."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, check_eq, report  # noqa: E402
import rl  # noqa: E402
import offline as O  # noqa: E402

rl.threads()
check(np.mean(rl.evaluate("CartPole-v1", O.expert_act, 5)) == 500, "the expert of the course balances for 500 steps")

# 12.1
d = O.collect(O.expert_act, 3, 0.0, seed=1)
check(len(d["s"]) == 1500 and d["returns"].tolist() == [500.0] * 3, "three expert episodes of 500 steps")
check(d["s"].dtype == np.float32 and d["a"].dtype == np.int64 and d["term"].sum() == 0, "kinds; never terminated")
check(np.allclose(d["s"][1:500], d["s2"][:499]), "s2 is the next s within an episode")
r = O.collect(O.expert_act, 20, 1.0, seed=1)
check(r["returns"].mean() < 40 and r["term"].sum() == 20, "eps = 1: random actions; each episode ends by falling")
check(all(np.array_equal(O.collect(O.expert_act, 2, 0.5, 7)[k], O.collect(O.expert_act, 2, 0.5, 7)[k])
          for k in ("s", "a")), "repeatable")

# 12.2
bc = O.train_bc(d["s"], d["a"], steps=2000, seed=0)
with torch.no_grad():
    acc = (bc(torch.as_tensor(d["s"])).argmax(dim=1).numpy() == d["a"]).mean()
check(acc > 0.9 and np.mean(O.greedy_returns(bc, 5)) == 500, "behaviour cloning copies the expert's actions "
      "(%.2f of them) and balances the pole" % acc)

# 12.3
torch.manual_seed(0)
q, qt = O.mlp(4, 2, 16), O.mlp(4, 2, 16)
b = (torch.randn(6, 4), torch.tensor([0, 1, 0, 1, 1, 0]), torch.ones(6), torch.randn(6, 4), torch.zeros(6))
l0 = O.cql_loss(q, qt, b, 0.99, 0.0)
l1 = O.cql_loss(q, qt, b, 0.99, 1.0)
with torch.no_grad():
    qs = q(b[0])
    extra = (torch.logsumexp(qs, dim=1) - qs.gather(1, b[1][:, None]).squeeze(1)).mean()
check(bool(torch.isclose((l1 - l0).detach(), extra)) and float(extra) > 0,
      "alpha times mean(logsumexp Q - Q(s, a)), which is > 0")

# 12.4
q0, qm0 = O.train_offline(d, 0.0, steps=6000, seed=0)
q1, qm1 = O.train_offline(d, 1.0, steps=6000, seed=0)
check(len(qm0) == 12 and qm0[-1] > qm1[-1], "without the penalty the values climb higher (%.0f against %.0f)"
      % (qm0[-1], qm1[-1]))
check(qm1[-1] < 100, "with it they stay below 100, the largest possible return")

# 12.5
sc = O.dagger(2, 50, seed=0, steps=500)
check(len(sc) == 3 and all(0 < x <= 500 for x in sc), "a score for the start and after each round")
first, order = O.expert_order(0)
bc50 = np.mean(O.greedy_returns(O.train_bc(first["s"][order[:50]], first["a"][order[:50]], 500, 0)))
check(sc[0] == bc50, "before the first round, DAgger is behaviour cloning on the same expert states")
check(O.dagger(1, 20, seed=4, steps=300) == O.dagger(1, 20, seed=4, steps=300), "repeatable")
report("test_offline")
