"""Tests of poison.py (Lab 7). Run: make test (or python3 test_poison.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

from labtest import check, check_eq, report, step  # noqa: E402
import sec  # noqa: E402
import poison as P  # noqa: E402

sec.seed(7)
sec.threads(1)
y = np.array([0, 1] * 50)
with step("7.1"):
    y2, idx = P.flip_random(y, 0.1, np.random.default_rng(0))
    check_eq(len(idx), 10, "number flipped")
    check(len(set(idx.tolist())) == 10, "no index flipped twice")
    check(((y2 != y).nonzero()[0] == idx).all(), "exactly the returned indices changed")
    check((y == np.array([0, 1] * 50)).all(), "the input is not changed")
with step("7.2"):
    m = np.arange(100, dtype=float)
    y3, idx = P.flip_targeted(y, m, 0.05)
    check_eq(idx.tolist(), [95, 96, 97, 98, 99], "the five largest margins")
    check((y3[idx] == 1 - y[idx]).all() and (y3[:95] == y[:95]).all(), "only those flipped")
    _, idx = P.flip_targeted(y, np.ones(100), 0.03)
    check_eq(idx.tolist(), [0, 1, 2], "ties: the lower index first")
with step("7.3"):
    x = np.array([10.0, 0.0, 2.0])
    r, l = P.near_copies(x, 6, 1, 0.1, np.random.default_rng(1))
    check(r.shape == (6, 3) and (l == 1).all(), "six rows labelled 1")
    check((r[:, 1] == 0).all() and (r >= 0).all(), "a zero stays zero; no negative values")
    check(np.abs(np.log(r[:, 0] / 10)).max() < 0.5, "the rows stay near x")
    r0, _ = P.near_copies(x, 3, 0, 0.0, np.random.default_rng(1))
    check(np.allclose(r0, x), "spread 0 gives copies")
with step("7.4"):
    g = np.random.default_rng(2)
    F = np.vstack([g.normal(0, 0.3, (30, 2)), g.normal(3, 0.3, (30, 2))])
    lab = np.array([0] * 30 + [1] * 30)
    lab[[3, 40]] = [1, 0]
    keep = P.knn_sanitise(F, lab, 5)
    check(not keep[3] and not keep[40], "the two flipped points are removed")
    check(keep.sum() == 58, "the other 58 are kept")
    F2 = np.vstack([F, g.normal(0, 0.05, (6, 2)) + [3, 3]])
    lab2 = np.concatenate([lab, [0] * 6])
    keep2 = P.knn_sanitise(F2, lab2, 5)
    check(keep2[-6:].all(), "a cluster of six poisons agrees with itself and stays")
    check_eq(len(keep2), 66, "one answer per point")
torch.manual_seed(0)


class Lin:
    """A stand-in for a network: four linear features of the pixels."""
    W = torch.randn(784, 4) / 28

    def features(self, x):
        return x.flatten(1) @ self.W


net = Lin()
base = torch.rand(1, 1, 28, 28) * 0.5 + 0.25
target = torch.rand(1, 1, 28, 28) * 0.5 + 0.25
with step("7.5"):
    with torch.no_grad():
        d0 = (net.features(base) - net.features(target)).norm().item()
    p, fd, pd = P.collide(net, base, target, beta=0.01, steps=100, lr=0.1)
    check(fd[0] < 0.1 * d0, "the poison's features are near the target's (%.3f vs %.3f)" % (fd[0], d0))
    check(p.min() >= 0 and p.max() <= 1 and p.shape == base.shape, "a valid image")
    check(pd.shape == (1,) and abs(pd[0] - (p - base).norm().item()) < 1e-5, "the pixel distance returned")
    check(pd[0] < (target - base).norm().item(), "the poison is nearer its base than the target is")
    p2, fd2, pd2 = P.collide(net, base, target, beta=10.0, steps=100, lr=0.1)
    check(pd2[0] < pd[0] and fd2[0] > fd[0], "a larger beta keeps the poison nearer its base, its features farther")
    check(not p.requires_grad, "the poison is returned without a graph")
    pb, fdb, pdb = P.collide(net, torch.cat([base, target * 0 + 0.5]), target, beta=0.01, steps=100, lr=0.1)
    check(pb.shape == (2, 1, 28, 28) and fdb.shape == (2,), "two bases give two poisons")
    check(abs(fdb[0] - fd[0]) < 1e-4, "each poison is made on its own")
with step("7.6"):
    g = np.random.default_rng(3)
    Fh = np.vstack([g.normal(-1, 0.5, (40, 4)), g.normal(1, 0.5, (40, 4))])
    yh = np.array([0] * 40 + [1] * 40)
    h = P.retrain_head(Fh, yh, epochs=200, lr=0.05, classes=2)
    acc = (h(torch.tensor(Fh, dtype=torch.float32)).argmax(1).numpy() == yh).mean()
    check(acc > 0.95, "the head learns two clusters (%.2f)" % acc)
    check(isinstance(h, torch.nn.Linear) and h.out_features == 2, "a linear head of 2 classes")
    h2 = P.retrain_head(Fh, yh, epochs=200, lr=0.05, classes=2)
    check(torch.equal(h.weight, h2.weight), "seeded: the same head twice")
report("poison")
