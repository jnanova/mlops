"""show_tensors.py (Lab 1): what broadcasting buys in time; how the step of a finite difference decides its error;
and the network of Advanced Machine Learning trained with the hand-written backward pass and with autograd, side by
side."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

import dl  # noqa: E402
import labplot  # noqa: E402
import tensors as T  # noqa: E402

labplot.setup()
print(dl.show_device())
torch.manual_seed(0)

# 1. All the distances: a Python loop over the rows, broadcasting, and the library
print("\nsquared distances between n points and n points in 64 dimensions (float32, best of 3 runs, ms)")
print("%6s %12s %12s %12s" % ("n", "loop", "sq_dists", "cdist"))
ns, times = [125, 250, 500, 1000, 2000], {"loop over rows": [], "sq_dists (broadcasting)": [], "torch.cdist": []}


def best(f):
    out = []
    for _ in range(3):
        t0 = time.perf_counter()
        f()
        out.append(time.perf_counter() - t0)
    return 1000 * min(out)


for n in ns:
    A, B = torch.randn(n, 64), torch.randn(n, 64)
    loop = best(lambda: torch.stack([((B - A[i]) ** 2).sum(dim=1) for i in range(n)]))
    bc = best(lambda: T.sq_dists(A, B))
    cd = best(lambda: torch.cdist(A, B) ** 2)
    for k, v in zip(times, (loop, bc, cd)):
        times[k].append(v)
    print("%6d %12.2f %12.2f %12.2f" % (n, loop, bc, cd))
fig, ax = plt.subplots(figsize=(6.0, 3.8))
for k, v in times.items():
    ax.plot(ns, v, marker="o", label=k)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xticks(ns)
ax.set_xticklabels([str(n) for n in ns])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xlabel("n (points in each set)")
ax.set_ylabel("time (ms, best of 3)")
ax.set_title("n x n squared distances in 64 dimensions")
ax.legend()
print(labplot.save(fig, "lab01_broadcast_time"))

# 2. The step of a central difference: too large is inexact, too small drowns in rounding
f = lambda x: (torch.sin(x) * torch.exp(x)).sum()          # noqa: E731
x = torch.tensor([0.7], dtype=torch.float64)
exact = float((torch.cos(x) + torch.sin(x)) * torch.exp(x))       # the derivative, worked out by hand
print("\ncentral difference of sin(x) exp(x) at x = 0.7: relative error for each step eps")
print("%8s %14s %14s" % ("eps", "float64", "float32"))
epss = [10.0 ** -k for k in range(1, 13)]
err = {"float64": [], "float32": []}
for e in epss:
    for name, dt in (("float64", torch.float64), ("float32", torch.float32)):
        xx = x.to(dt)
        g = (f(xx + e) - f(xx - e)) / (2 * e)
        err[name].append(max(abs(float(g) - exact) / abs(exact), 1e-17))
    print("%8.0e %14.2e %14.2e" % (e, err["float64"][-1], err["float32"][-1]))
fig, ax = plt.subplots(figsize=(6.0, 3.8))
for k, v in err.items():
    ax.plot(epss, v, marker="o", label=k)
ax.set_xscale("log")
ax.set_yscale("log")
ax.invert_xaxis()
ax.set_xlabel("step eps (smaller to the right)")
ax.set_ylabel("relative error of the derivative")
ax.set_title("Central differences: the error falls, then rises again")
ax.legend()
print(labplot.save(fig, "lab01_eps"))

# 3. The network of Advanced Machine Learning, trained twice: hand-written gradients and autograd
n = 400
t = torch.rand(n, dtype=torch.float64) * torch.pi
upper = torch.rand(n) < 0.5
X = torch.where(upper[:, None], torch.stack([torch.cos(t), torch.sin(t)], 1),
                torch.stack([1 - torch.cos(t), 0.5 - torch.sin(t)], 1)) + 0.15 * torch.randn(n, 2, dtype=torch.float64)
y = (~upper).to(torch.float64)
P = T.init(2, 16, seed=0)
gm = T.manual_backward(P, T.forward(P, X)[1], y)
ga = T.autograd_backward(P, X, y)
print("\ntwo moons, 400 points; largest difference between the two backward passes: %.1e" %
      max(float((gm[k] - ga[k]).abs().max()) for k in P))
curves = {}
for name in ("by hand", "autograd"):
    Q = {k: v.clone() for k, v in P.items()}
    g = torch.Generator().manual_seed(1)
    hist = []
    for epoch in range(200):
        order = torch.randperm(n, generator=g)
        for s in range(0, n, 32):
            b = order[s:s + 32]
            if name == "by hand":
                grads = T.manual_backward(Q, T.forward(Q, X[b])[1], y[b])
            else:
                grads = T.autograd_backward(Q, X[b], y[b])
            for k in Q:
                Q[k] -= 0.5 * grads[k]
        hist.append(float(T.bce(T.forward(Q, X)[0], y)))
    curves[name] = hist
    acc = float(((T.forward(Q, X)[0] > 0.5).to(torch.float64) == y).double().mean())
    print("%-9s loss after 1, 10, 200 epochs: %.4f %.4f %.4f; accuracy %.3f" % (name, hist[0], hist[9], hist[-1], acc))
print("largest difference between the two loss curves: %.1e" %
      max(abs(a - b) for a, b in zip(curves["by hand"], curves["autograd"])))
fig, ax = plt.subplots(figsize=(6.0, 3.8))
ax.plot(range(1, 201), curves["by hand"], lw=4, alpha=0.4, label="backward pass by hand")
ax.plot(range(1, 201), curves["autograd"], ls="--", label="autograd")
ax.set_xscale("log")
ax.set_xlabel("epoch")
ax.set_ylabel("training loss (cross-entropy)")
ax.set_title("The same network, the same steps: one curve")
ax.legend()
print(labplot.save(fig, "lab01_two_backwards"))
