"""show_kernels.py (Lab 5): kernel ridge regression on the known curve for three widths; saturated fat with and
without a kernel, and the cost as n grows; kernel PCA of the two rings."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.kernel_ridge import KernelRidge  # noqa: E402

import kernels as K  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402

labplot.setup()
x, y = mlhelp.curve(40, 0.3, seed=0)
grid = np.linspace(0, 1, 201).reshape(-1, 1)
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.0), sharey=True)
for ax, g in zip(axs, [1.0, 30.0, 1000.0]):
    a = K.krr_fit(K.rbf_gram(x, x, g), y, 0.1)
    f = K.krr_predict(K.rbf_gram(grid, x, g), a)
    ax.scatter(x, y, s=12, color="black")
    ax.plot(grid, mlhelp.f_true(grid.ravel()), ls="--", color="grey", lw=1)
    ax.plot(grid, f, color=labplot.PALETTE[0], lw=1.8)
    ax.set_title("gamma = %g" % g)
    ax.set_xlabel("x")
    print("gamma %7g: mean squared error to the truth %.4f" % (g, np.mean((f - mlhelp.f_true(grid.ravel())) ** 2)))
axs[0].set_ylabel("y")
axs[0].set_ylim(-1.8, 1.8)
print(labplot.save(fig, "lab05_krr_gamma"))

p = labdata.load_release()
Xa, ya, Xv, yv = K.frames_satfat(p)
print(K.satfat_models(Xa, ya, Xv, yv).round(3).to_string())
Xa6, ya6, _, _ = K.frames_satfat(p, n_fit=6000)
for n in (1000, 2000, 4000, 6000):
    t = time.perf_counter()
    KernelRidge(alpha=0.1, kernel="rbf", gamma=0.2).fit(Xa6[:n], ya6[:n])
    print("KernelRidge, n = %4d: %.2f s to fit; the n x n matrix takes %3.0f MB" % (n, time.perf_counter() - t, n * n * 8 / 1e6))

Xr, yr = mlhelp.rings(400, seed=0)
Z1, Z2 = K.kpca_rings(Xr)
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
cols = np.array([labplot.PALETTE[0], labplot.PALETTE[3]])[yr]
axs[0].scatter(Xr[:, 0], Xr[:, 1], s=6, c=cols)
axs[0].set_title("two rings")
axs[1].scatter(Z1[:, 0], np.zeros(400) + np.random.default_rng(0).uniform(-0.1, 0.1, 400), s=6, c=cols)
axs[1].set_title("linear PCA: coordinate 1")
axs[1].set_yticks([])
axs[2].scatter(Z2[:, 0], Z2[:, 2], s=6, c=cols)
axs[2].set_xlabel("kernel coordinate 1")
axs[2].set_ylabel("kernel coordinate 3")
axs[2].set_title("RBF kernel PCA")
for ax in axs[:2]:
    ax.set_aspect("equal") if ax is axs[0] else None
print(labplot.save(fig, "lab05_kpca_rings"))
