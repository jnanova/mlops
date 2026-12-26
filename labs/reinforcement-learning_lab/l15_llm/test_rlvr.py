"""Tests of rlvr.py (Lab 15). Run: make test (or python3 test_rlvr.py). About 15 seconds."""
import os
import sys
from math import comb

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from labtest import check, report  # noqa: E402
import rl  # noqa: E402
import adder as A  # noqa: E402
import rlvr as R  # noqa: E402

rl.threads()
base = A.load()
# 15.1
x = torch.full((2, A.L), A.PAD, dtype=torch.long)
for i, text in enumerate(["07+45=52$", "99+99=198$"]):
    x[i, :len(text)] = torch.tensor(A.encode(text))
with torch.no_grad():
    logp, mask = R.answer_logp(base, x)
check(logp.shape == (2, A.L - 1) and mask.shape == (2, A.L - 1), "one entry for each position but the first")
check(mask[0].tolist() == [False] * 5 + [True] * 3 + [False] and mask[1].tolist() == [False] * 5 + [True] * 4,
      "the mask covers the answer and its $, nothing else")
with torch.no_grad():
    lp = F.log_softmax(base(x[:1])[0, :, :A.NTOK], dim=-1)
by_hand = sum(float(lp[t, x[0, t + 1]]) for t in (5, 6, 7))
check(np.isclose(float(logp[0].sum()), by_hand, atol=1e-5), "the answer's log-probability agrees with one by hand")
check(float(logp[0, :5].abs().sum()) == 0.0 and float(logp[0, 8]) == 0.0, "positions outside the mask hold 0")
rows = torch.full((199, A.L), A.PAD, dtype=torch.long)
for c in range(199):
    t = A.encode("07+45=%d$" % c)
    rows[c, :len(t)] = torch.tensor(t)
with torch.no_grad():
    total = float(R.answer_logp(base, rows)[0].sum(dim=1).exp().sum())
check(0.95 < total <= 1.0 + 1e-5, "the probabilities of the 199 well-formed answers add up to at most 1 (%.4f)" % total)
# 15.2
pairs = [(7, 45), (7, 45), (7, 45), (7, 45), (57, 38)]
check(list(R.exact_reward(["52", "42", None, "", "95"], pairs)) == [1, 0, 0, 0, 1], "the exact verifier")
check(list(R.last_digit_reward(["52", "42", None, "", "85"], pairs)) == [1, 1, 0, 0, 1], "the last-digit verifier")
# 15.3
adv = R.group_advantages([1, 0, 0, 0, 1, 1, 1, 1], 4)
check(np.allclose(adv[:4], [np.sqrt(3), -1 / np.sqrt(3), -1 / np.sqrt(3), -1 / np.sqrt(3)], atol=1e-4),
      "a group with one right answer: +1.73 for it, -0.58 for the others")
check(np.allclose(adv[4:], 0.0), "a group whose answers all score the same teaches nothing")
check(np.allclose(R.group_advantages([1, 0, 0, 0], 4, scale=False), [0.75, -0.25, -0.25, -0.25]), "without the scale")
# 15.4
p = torch.tensor([0.5, 0.3, 0.2])
q = torch.tensor([0.2, 0.3, 0.5])
g = torch.Generator().manual_seed(4)
xs = torch.multinomial(p, 200_000, replacement=True, generator=g)
est = float(R.kl_k3(p.log()[xs], q.log()[xs]).mean())
true = float((p * (p / q).log()).sum())
check(abs(est - true) < 0.01, "averaged over samples from pi it estimates KL(pi || ref) (%.4f, true %.4f)" % (est, true))
check(float(R.kl_k3(p.log(), p.log()).abs().max()) == 0.0 and float(R.kl_k3(p.log(), q.log()).min()) >= 0.0,
      "zero where the two agree, never negative")
# 15.5
check(np.allclose(R.pass_at_k(16, [0, 16, 4], 1), [0.0, 1.0, 0.25]), "pass@1 is the share right")
ok = all(np.isclose(R.pass_at_k(n, [c], k)[0], 1 - comb(n - c, k) / comb(n, k))
         for n in (4, 10, 16) for c in range(n + 1) for k in range(1, n + 1))
check(ok, "pass@k = 1 - C(n - c, k) / C(n, k) for every n, c and k tried")
# 15.6
before = [p_.detach().clone() for p_ in base.parameters()]
with rl.Timer() as t:
    pol, h = R.grpo(base, steps=40, seed=0)
check(all(torch.equal(a, b) for a, b in zip(before, base.parameters())), "the reference (the given model) is unchanged")
check(np.mean(h["reward"][-10:]) > np.mean(h["reward"][:10]) + 0.05,
      "the reward rises in 40 steps (%.3f to %.3f)" % (np.mean(h["reward"][:10]), np.mean(h["reward"][-10:])))
check(h["kl"][0] < 1e-6 and h["kl"][-1] > 0.01, "the KL starts at 0 and grows as the policy moves")
pol2, h2 = R.grpo(base, steps=5, seed=0)
check(np.allclose(h2["reward"], h["reward"][:5]), "a run is repeatable: the same seed, the same rewards")
print("  (%.0f s for the 40-step run)" % t.seconds)
report("test_rlvr")
