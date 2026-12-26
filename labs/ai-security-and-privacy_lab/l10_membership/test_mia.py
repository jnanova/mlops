"""Tests of mia.py (Lab 10). Run: make test (or python3 test_mia.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import sec  # noqa: E402
import mia as M  # noqa: E402

sec.seed(10)
sec.threads(1)


class Fixed(torch.nn.Module):
    def __init__(self, z):
        super().__init__()
        self.z = z

    def forward(self, x):
        return self.z[: len(x)]


z = torch.tensor([[2.0, 0.0, 0.0], [0.0, 0.0, 5.0], [1.0, 1.0, 1.0]])
with step("10.1"):
    s = M.loss_scores(Fixed(z), torch.zeros(3, 1), [0, 0, 1])
    want = -np.array([np.log(1 + 2 * np.exp(-2)), 5 + np.log(1 + 2 * np.exp(-5)), np.log(3)])
    check(np.allclose(s, want, atol=1e-5), "minus the cross-entropy")
    sure = M.loss_scores(Fixed(torch.tensor([[30.0, 0.0, 0.0]])), torch.zeros(1, 1), [0])
    check(1e-13 < -sure[0] < 3e-13, "a sure prediction keeps a loss above 0 (double precision)")
with step("10.2"):
    fpr, tpr = M.roc(np.array([3.0, 2.0]), np.array([1.0, 2.0, 0.0]))
    check(np.allclose(fpr, [0, 0, 1 / 3, 2 / 3, 1]) and np.allclose(tpr, [0, 0.5, 1, 1, 1]), "a small curve, a tie")
    f2, t2 = M.roc(np.arange(10.0), np.arange(10.0) - 100)
    check(np.allclose(t2[:11], np.linspace(0, 1, 11)) and f2[10] == 0, "perfect separation")
fpr, tpr = np.array([0, 0, 1 / 3, 2 / 3, 1]), np.array([0, 0.5, 1, 1, 1])    # the small curve of step 10.2
with step("10.3"):
    check_eq(M.tpr_at(fpr, tpr, 0.0), 0.5, "TPR at FPR 0")
    check_eq(M.tpr_at(fpr, tpr, 0.4), 1.0, "TPR at FPR 0.4")
    check(abs(M.auc(fpr, tpr) - (1 / 3 * 0.75 + 2 / 3)) < 1e-9, "AUC with the tie counted as half")
with step("10.4"):
    p = M.phi(Fixed(z), torch.zeros(3, 1), [0, 2, 1])
    p0 = np.exp(2) / (np.exp(2) + 2)
    check(np.allclose(p, [np.log(p0 / (1 - p0)), 5 - np.log(2), -np.log(2)], atol=1e-9), "log(p / (1 - p))")
    big = M.phi(Fixed(torch.tensor([[60.0, 0.0, 0.0]])), torch.zeros(1, 1), [0])
    check(abs(big[0] - (60 - np.log(2))) < 1e-6, "stable for a sure model")
with step("10.5"):
    m = M.shadow_masks(400, 8, np.random.default_rng(0))
    check(m.shape == (8, 400) and (m.sum(0) == 4).all(), "each example in half the shadows")
    check(0.4 < m.mean(1).min() and m.mean(1).max() < 0.6, "each shadow trains on about half")
g = np.random.default_rng(1)
n, K = 400, 16
masks = np.zeros((K, n), dtype=bool)          # as shadow_masks makes them, so that 10.6 and 10.7 need not wait for it
for i in range(n):
    masks[g.permutation(K)[:K // 2], i] = True
base = g.normal(0, 2, n)
phi_sh = base + 3.0 * masks + g.normal(0, 0.5, (K, n))
member = g.random(n) < 0.5
phi_t = base + 3.0 * member + g.normal(0, 0.5, n)
with step("10.6"):
    sc = M.lira_offline(phi_t, phi_sh, masks)
    f, t = M.roc(sc[member], sc[~member])
    check(M.auc(f, t) > 0.95, "offline LiRA separates (AUC %.3f)" % M.auc(f, t))
    f0, t0 = M.roc(phi_t[member], phi_t[~member])
    check(M.auc(f, t) > M.auc(f0, t0) + 0.1, "better than a threshold on phi alone (%.3f)" % M.auc(f0, t0))
    check(np.all(sc <= 0), "a log-probability")
with step("10.7"):
    so = M.lira_online(phi_t, phi_sh, masks)
    f, t = M.roc(so[member], so[~member])
    check(M.auc(f, t) > 0.95, "online LiRA separates (AUC %.3f)" % M.auc(f, t))
    check(M.tpr_at(f, t, 0.01) > 0.5, "with a high TPR at 1% FPR")
    s2 = M.lira_online(phi_t, phi_sh, masks, global_sd=False)
    check(s2.shape == (n,) and np.isfinite(s2).all(), "per-example spreads work too")
report("mia")
