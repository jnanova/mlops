"""Tests of optim.py (Lab 15). Run: make test (or python3 test_optim.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import optim as O  # noqa: E402

g = np.array([1.0, -2.0])
w = np.zeros(2)

# 15.1
m = O.Momentum(0.1, 0.9)
w1 = m.step("w", w, g)
w2 = m.step("w", w1, g)
check(np.allclose(w1, -0.1 * g) and np.allclose(w2, w1 - 0.1 * 1.9 * g), "momentum: the second step is 1.9 times the first")
check(np.allclose(O.Momentum(0.1, 0.0).step("w", w, g), O.SGD(0.1).step("w", w, g)), "beta 0 is plain SGD")

# 15.2
r = O.RMSProp(0.1, 0.9, 0.0)
check(np.allclose(r.step("w", w, g), -0.1 * np.sign(g) / np.sqrt(0.1)), "RMSProp: the first step has the same size on every coordinate")

# 15.3
a = O.Adam(0.1)
check(np.allclose(a.step("w", w, g), -0.1 * np.sign(g), atol=1e-6), "Adam's first step: lr times the sign, thanks to the correction")
a.step("other", w, 10 * g)
check(a.t["w"] == 1 and a.t["other"] == 1, "one state for each parameter")

# 15.4
best_sgd = O.steps_to_reach(O.SGD(2 / 26))
check(80 < best_sgd < 200, "the best constant step for SGD needs about a hundred steps")
check(O.steps_to_reach(O.SGD(0.081)) == 5000, "a step a little too large diverges across the valley")
check(O.steps_to_reach(O.Momentum(4 / 36, 4 / 9)) < best_sgd / 3, "tuned momentum: three times faster or more")
check(O.steps_to_reach(O.Adam(0.5)) < 5000, "Adam gets there")
check(O.steps_to_reach(O.RMSProp(0.05)) == 5000, "RMSProp with a constant step only hovers near the bottom")

# training the network (given) with the optimisers
p = labdata.load_release()
Xa, ya, Xv, yv = O.frames_nova(p)
s = StandardScaler().fit(np.log1p(Xa))
A = s.transform(np.log1p(Xa))
h = O.train(O.Adam(0.001), A, ya, epochs=10)
check(h[-1] < h[0], "Adam trains the network")
hm = O.train(O.Momentum(0.1, 0.9), A, ya, epochs=10)
check(hm[-1] < h[-1], "after 10 epochs, momentum with a larger step is further on")

# 15.5
t = O.final_table(Xa, ya, Xv, yv)
check_eq(list(t.index), ["logistic regression", "neural network", "HistGradientBoosting", "LightGBM"], "four models")
check(t.loc["neural network", "AUC"] > t.loc["logistic regression", "AUC"], "the network beats the straight line")
check(t.loc["LightGBM", "AUC"] > t.loc["neural network", "AUC"] + 0.05, "boosted trees beat the network on this table")
report("test_optim")
