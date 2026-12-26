"""Tests of autodiff.py (Lab 14). Run: make test (or python3 test_autodiff.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import mlhelp  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
from autodiff import MLP, Value, bce, topological_order, train_value_mlp  # noqa: E402

# 14.1
a, b = Value(2.0), Value(-3.0)
c = a * b
check(c.data == -6.0, "2 x -3")
c.grad = 1.0
c._back()
check(a.grad == -3.0 and b.grad == 2.0, "the product rule, backwards")

# 14.2
for f, df, x in [(lambda v: v ** 3, lambda t: 3 * t ** 2, 1.5), (lambda v: v.exp(), math.exp, 0.7),
                 (lambda v: v.log(), lambda t: 1 / t, 2.0), (lambda v: v.relu(), lambda t: float(t > 0), -1.0),
                 (lambda v: v.sigmoid(), lambda t: math.exp(-t) / (1 + math.exp(-t)) ** 2, 0.3)]:
    v = Value(x)
    out = f(v)
    out.grad = 1.0
    out._back()
    check(abs(v.grad - df(x)) < 1e-12, "the derivative of %s at %g" % (out.op, x))

# 14.3
a = Value(1.0)
b = a * 2
c = a + b
d = c * c
order = topological_order(d)
check_eq(len(order), 5, "a, 2, b, c, d: each once")
pos = {id(v): i for i, v in enumerate(order)}
check(pos[id(a)] < pos[id(b)] < pos[id(c)] < pos[id(d)], "every Value after its parents")

# 14.4
d.backward()
check(d.data == 9.0 and a.grad == 18.0, "d = (a + 2a)^2 = 9a^2: dd/da = 18a = 18 (a is used twice)")
x, y = Value(0.5), Value(-1.5)
f = (x * y + x.exp()).sigmoid() + (y * y).log()
f.backward()
h = 1e-6
F = lambda u, w: 1 / (1 + math.exp(-(u * w + math.exp(u)))) + math.log(w * w)  # noqa: E731
check(abs(x.grad - (F(0.5 + h, -1.5) - F(0.5 - h, -1.5)) / (2 * h)) < 1e-6, "a longer expression: d/dx")
check(abs(y.grad - (F(0.5, -1.5 + h) - F(0.5, -1.5 - h)) / (2 * h)) < 1e-6, "and d/dy")

# 14.5
check(abs(bce(Value(0.5), 1).data - math.log(2)) < 1e-12, "p = 1/2: log 2")
pv = Value(0.8)
bce(pv, 1).backward()
check(abs(pv.grad + 1 / 0.8) < 1e-12, "d/dp of -log p is -1/p")

# 14.6
X, yy = mlhelp.moons(60, noise=0.1, seed=0)
model, hist = train_value_mlp(X.tolist(), yy.tolist(), [2, 8, 1], lr=1.0, epochs=100, seed=0)
check_eq(len(hist), 100, "one loss per epoch")
check(hist[-1] < 0.5 * hist[0], "the loss halves")
acc = np.mean([(model([Value(v) for v in r]).data >= 0.5) == t for r, t in zip(X.tolist(), yy)])
check(acc > 0.85, "the moons: above 85% after 100 steps")
check_eq(len(MLP([2, 8, 1]).parameters()), 2 * 8 + 8 + 8 + 1, "33 parameters")
report("test_autodiff")
