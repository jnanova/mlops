"""Tests of pg.py (Lab 13). Run: make test (or python3 test_pg.py). About half a minute."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, report  # noqa: E402
import rl  # noqa: E402
import pg  # noqa: E402

rl.threads()
# 13.1
g = rl.rng(0)
W, b, s = g.normal(size=(2, 4)), g.normal(size=2), g.normal(size=4)
for a in (0, 1):
    gW, gb = pg.score_by_hand(W, b, s, a)
    Wt = torch.tensor(W, requires_grad=True)
    bt = torch.tensor(b, requires_grad=True)
    torch.log_softmax(Wt @ torch.tensor(s) + bt, dim=0)[a].backward()
    check(np.allclose(gW, Wt.grad.numpy()) and np.allclose(gb, bt.grad.numpy()), "action %d: by hand = autograd" % a)
gW, gb = pg.score_by_hand(W, b, s, 0)
check(np.isclose(gb.sum(), 0.0), "the score of b sums to 0 over the actions' logits")

# 13.2
check(np.allclose(pg.returns_to_go(np.array([1.0, 1.0, 1.0]), 0.5), [1.75, 1.5, 1.0]), "1 + 0.5 + 0.25, ...")
check(np.allclose(pg.returns_to_go(np.ones(500), 0.99)[0], (1 - 0.99 ** 500) / 0.01), "500 steps of 1")

# 13.3
r0, _, _ = pg.reinforce(150, baseline=False, seed=0)
r1, p1, v1 = pg.reinforce(150, baseline=True, seed=0)
check(r1[100:].mean() > 2 * r1[:20].mean(), "with a baseline, the returns grow in 150 episodes (%.0f -> %.0f)"
      % (r1[:20].mean(), r1[100:].mean()))
check(r1[100:].mean() > r0[100:].mean(), "the baseline helps (%.0f against %.0f)" % (r1[100:].mean(), r0[100:].mean()))
ra, _, _ = pg.reinforce(5, baseline=True, seed=3)
rb, _, _ = pg.reinforce(5, baseline=True, seed=3)
check(np.array_equal(ra, rb), "repeatable")

# 13.4
plain, based = pg.gradient_samples(p1, v1, 40, seed=500)
n_par = sum(p.numel() for p in p1.parameters())
check(plain.shape == (40, n_par) and based.shape == (40, n_par), "one gradient per episode")
vp, vb = plain.var(axis=0).sum(), based.var(axis=0).sum()
check(vb < vp, "the baseline lowers the variance of the gradient (%.3g against %.3g)" % (vb, vp))

# 13.5
rac, _ = pg.actor_critic(120, seed=0)
check(len(rac) == 120 and rac[90:].mean() > 1.5 * rac[:20].mean(), "actor-critic improves in 120 episodes "
      "(%.0f -> %.0f)" % (rac[:20].mean(), rac[90:].mean()))
report("test_pg")
