"""Tests of mlp.py (Lab 13). Run: make test (or python3 test_mlp.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

import labdata  # noqa: E402
import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import mlp  # noqa: E402

# 13.1
P = mlp.init(400, 300, seed=0)
check(P["W1"].shape == (400, 300) and P["W2"].shape == (300, 1) and P["b1"].shape == (300,), "the shapes")
check(abs(P["W1"].std() - np.sqrt(2 / 400)) < 0.002 and np.all(P["b1"] == 0), "He initialisation: sd sqrt(2 / d)")

# 13.2, 13.3
P = mlp.init(2, 3, seed=1)
X = np.array([[1.0, -1.0], [0.5, 2.0]])
p, cache = mlp.forward(P, X)
z1 = X @ P["W1"]
check(np.allclose(p, 1 / (1 + np.exp(-(np.maximum(z1, 0) @ P["W2"]).ravel()))), "the forward pass by hand")
check(set(cache) >= {"X", "z1", "a1", "p"}, "the cache")
check(abs(mlp.loss(np.array([0.5, 0.5]), [0, 1]) - np.log(2)) < 1e-12, "p = 1/2: loss log 2")
check(np.isfinite(mlp.loss(np.array([0.0, 1.0]), [1, 0])), "certain and wrong: large but finite")

# 13.4, 13.5
Xm, ym = mlhelp.moons(40, noise=0.1, seed=0)
P = mlp.init(2, 5, seed=0)
g = mlp.backward(P, mlp.forward(P, Xm)[1], ym)
check(all(g[k].shape == P[k].shape for k in P), "one gradient for each parameter, of the same shape")
check(mlp.grad_check(P, Xm, ym) < 1e-6, "backprop agrees with finite differences")

# 13.6
Xx = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]])
yx = np.array([0, 1, 1, 0])
Px, hx = mlp.train(Xx, yx, hidden=8, lr=1.0, epochs=2000, batch=4, seed=0)
check_eq(list(mlp.predict(Px, Xx)), [0, 1, 1, 0], "XOR, which no straight line can do")
check(hx[-1] < 0.05 and hx[-1] < hx[0], "the loss falls")
Xm, ym = mlhelp.moons(400, noise=0.15, seed=0)
Pm, hm = mlp.train(Xm, ym, hidden=16, lr=0.5, epochs=300, batch=32, seed=0)
check(np.mean(mlp.predict(Pm, Xm) == ym) > 0.95, "two moons: above 95%")

# on the data
p_ = labdata.load_release()
Xa, ya, Xv, yv = mlp.frames_nova(p_)
check_eq(Xa.shape[1], 7, "seven nutrients")
Pn, hn = mlp.train(Xa, ya, hidden=32, lr=0.1, epochs=100, batch=32, seed=0)
acc = np.mean(mlp.predict(Pn, Xv) == yv)
lr = LogisticRegression().fit(Xa, ya).score(Xv, yv)
check(acc > lr, "the network beats logistic regression on NOVA 4")
report("test_mlp")
