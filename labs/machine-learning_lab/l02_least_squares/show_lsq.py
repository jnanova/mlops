"""show_lsq.py (Lab 2): the descent of the loss for three learning rates, and the path of the weights."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import labplot  # noqa: E402
import mlhelp  # noqa: E402
import lsq as S  # noqa: E402

labplot.setup()
X, y = mlhelp.linear(200, w=(2.0, -1.0, 0.5), noise=1.0, seed=0)
Z = S.standardise(X)[0]
print("normal equations:", S.normal_equations(X, y).round(4))
print("QR:              ", S.qr_solve(X, y).round(4))
fig, ax = plt.subplots(figsize=(5.8, 3.5))
for lr, c in ((0.01, 0), (0.1, 1), (0.9, 2)):
    _, losses = S.gradient_descent(Z, y, lr=lr, steps=60)
    ax.plot(losses, color=labplot.PALETTE[c], label="learning rate %g" % lr)
best = np.mean((S.design(Z) @ S.normal_equations(Z, y) - y) ** 2)
ax.axhline(best, color="#999999", ls="--", lw=1)
ax.text(59, best * 1.15, "least-squares minimum", ha="right", fontsize=8, color="#555555")
ax.set_yscale("log")
ax.set_xlabel("step")
ax.set_ylabel("mean squared error")
ax.legend()
print(labplot.save(fig, "lab02_descent"))
for d, (r, s) in S.condition_numbers(np.linspace(0, 10, 50), [1, 2, 4, 6, 8]).items():
    print("degree %d: condition number %.3g raw, %.3g standardised" % (d, r, s))
