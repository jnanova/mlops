"""show_autodiff.py (Lab 14): the graph of a small expression and its gradients; the engine against the NumPy
network of Lab 13; a network of Values trained on two moons."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import mlhelp  # noqa: E402
from autodiff import Value, topological_order, train_value_mlp  # noqa: E402

labplot.setup()
x, w, b = Value(2.0), Value(-0.5), Value(0.3)
z = x * w + b
p = z.sigmoid()
L = -(p.log())
L.backward()
print("L = -log sigmoid(x w + b) at x = 2, w = -0.5, b = 0.3: L = %.6f" % L.data)
print("dL/dw = %.6f (by the formula (p - 1) x: %.6f)" % (w.grad, (p.data - 1) * 2))
print("dL/db = %.6f (by the formula p - 1: %.6f)" % (b.grad, p.data - 1))
print("the graph, in topological order:")
for v in topological_order(L):
    print("  %-8s data %9.5f  grad %9.5f" % (v.op or "input", v.data, v.grad))

X, y = mlhelp.moons(60, noise=0.1, seed=0)
t = time.perf_counter()
model, hist = train_value_mlp(X.tolist(), y.tolist(), [2, 8, 1], lr=1.0, epochs=100, seed=0)
secs = time.perf_counter() - t
n_ops = len(topological_order(sum((model([Value(v) for v in r]) for r in X.tolist()), Value(0.0))))
acc = np.mean([(model([Value(v) for v in r]).data >= 0.5) == tt for r, tt in zip(X.tolist(), y)])
print("60 points, 33 parameters, 100 full-batch steps: %.1f s; about %d Values in one pass over the data" % (secs, n_ops))
print("loss %.3f -> %.3f; training accuracy %.3f" % (hist[0], hist[-1], acc))
g0, g1 = np.meshgrid(np.linspace(-1.5, 2.5, 60), np.linspace(-1.0, 1.5, 45))
Z = np.array([model([Value(a), Value(c)]).data for a, c in zip(g0.ravel(), g1.ravel())]).reshape(g0.shape)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].plot(hist)
axs[0].set_xlabel("step")
axs[0].set_ylabel("mean cross-entropy")
axs[0].set_title("training with the Value engine")
axs[1].contourf(g0, g1, Z, levels=[0, 0.5, 1], colors=["#cfe3f3", "#f6d9c4"])
axs[1].contour(g0, g1, Z, levels=[0.5], colors="black", linewidths=0.8)
axs[1].scatter(X[:, 0], X[:, 1], c=np.array([labplot.PALETTE[0], labplot.PALETTE[3]])[y], s=14, edgecolors="black",
               linewidths=0.3)
axs[1].set_title("the boundary it learnt")
print(labplot.save(fig, "lab14_value_mlp"))
