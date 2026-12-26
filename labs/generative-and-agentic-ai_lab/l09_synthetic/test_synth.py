"""Tests of synth.py (Lab 9). Run: make test (or python3 test_synth.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

from labtest import check, report  # noqa: E402
import synth as S  # noqa: E402

rng = np.random.default_rng(9)
X, y = S.load_table("train")
check(X.shape[1] == 7 and len(X) == len(y) > 2000 and set(np.unique(y)) == {0, 1, 2, 3, 4}, "the table loads")

# 9.1
Z = rng.normal(size=(3000, 3)) @ np.array([[1, 0.5, 0], [0, 1, 0.2], [0, 0, 0.5]])
yy = np.repeat([0, 1, 2], 1000)
Z[yy == 1] += 4
m = S.fit_gauss(Z, yy)
check(set(m) == {0, 1, 2}, "one Gaussian per class")
check(np.allclose(m[1][0], Z[yy == 1].mean(0)) and np.allclose(m[2][1], np.cov(Z[yy == 2], rowvar=False)),
      "means and covariances of each class")
s = S.sample_gauss(m, yy, np.random.default_rng(0))
check(s.shape == Z.shape and abs(s[yy == 1, 0].mean() - 4) < 0.15, "samples come from the right class")

# 9.2
a = rng.normal(size=(500, 2))
check(np.allclose(S.ks(a, a), 0), "KS of a sample with itself is 0")
b = a + np.array([0, 100])
check(np.allclose(S.ks(a, b), [0, 1]), "a column moved far away: KS 1")
x1, x2 = np.array([[1.0], [2.0], [3.0]]), np.array([[2.5], [3.5]])
check(abs(S.ks(x1, x2)[0] - 2 / 3) < 1e-9, "KS by hand: 2/3")
try:
    from scipy.stats import ks_2samp
    c = rng.normal(0.3, 1, size=(400, 1))
    check(abs(S.ks(a[:, :1], c)[0] - ks_2samp(a[:, 0], c[:, 0]).statistic) < 1e-12, "the same as scipy's ks_2samp")
except ImportError:
    pass

# 9.3
Zt = rng.normal(size=(600, 2)) + np.repeat([[0, 0], [3, 3]], 300, axis=0)
yt = np.repeat([0, 1], 300)
check(S.tstr(Zt, yt, Zt, yt) > 0.95, "separable classes: high accuracy")
check(S.tstr(Zt, 1 - yt, Zt, yt) < 0.05, "labels swapped in training: accuracy near 0")

# 9.4
T = rng.normal(size=(200, 3))
check(np.allclose(S.dcr(T, T), 0, atol=1e-6), "copies are at distance 0")
P = T[:5] + np.array([3.0, 4.0, 0.0])
d = S.dcr(P, T[:5])
check(np.all(d <= 5 + 1e-9), "distance at most to the row it was moved from")
brute = np.array([np.sqrt(((T - p) ** 2).sum(1)).min() for p in P])
check(np.allclose(S.dcr(P, T), brute), "the same as a brute-force search")

# 9.5
fit = lambda d: (d.mean(), d.std())  # noqa: E731
sample = lambda m, n, g: g.normal(m[0], m[1], size=n)  # noqa: E731
data = rng.normal(5, 2, size=100)
ms = S.generations(fit, sample, data, 3, 50, "replace", np.random.default_rng(1))
check(len(ms) == 4 and ms[0] == fit(data), "n_gen + 1 models, the first fitted on the data")
g = np.random.default_rng(1)
s1 = sample(ms[0], 50, g)
check(np.allclose(ms[1], fit(s1)), "replace: generation 1 is fitted on generation 0's samples")
ma = S.generations(fit, sample, data, 2, 50, "accumulate", np.random.default_rng(1))
g = np.random.default_rng(1)
s1 = sample(ma[0], 50, g)
s2 = sample(ma[1], 50, g)
check(np.allclose(ma[2], fit(np.concatenate([data, s1, s2]))), "accumulate: the data and every sample")

report("test_synth")
