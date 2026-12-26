"""show_gp.py (Lab 6): the GP posterior on the known curve as points arrive; the marginal likelihood against the
length scale; saturated fat of biscuits and cakes with its 95% band."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import gp  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402

labplot.setup()
x, y = mlhelp.curve(20, 0.3, seed=0)
grid = np.linspace(0, 1, 201).reshape(-1, 1)
fig, axs = plt.subplots(1, 4, figsize=(11.0, 2.9), sharey=True)
order = np.random.default_rng(2).permutation(20)
rng = np.random.default_rng(0)
for ax, n in zip(axs, [0, 2, 6, 20]):
    idx = order[:n]
    if n:
        m, s = gp.gp_predict(x[idx], y[idx], grid, 0.2, 1.0, 0.3)
        K = gp.rbf(x[idx], x[idx], 0.2) + 0.09 * np.eye(n)
        Ks = gp.rbf(x[idx], grid, 0.2)
        cov = gp.rbf(grid, grid, 0.2) - Ks.T @ np.linalg.solve(K, Ks)
    else:
        m, s, cov = np.zeros(201), np.ones(201), gp.rbf(grid, grid, 0.2)
    for f in rng.multivariate_normal(m, cov + 1e-8 * np.eye(201), 4):
        ax.plot(grid, f, lw=0.7, alpha=0.8, color=labplot.PALETTE[3])
    ax.fill_between(grid.ravel(), m - 1.96 * s, m + 1.96 * s, color=labplot.PALETTE[0], alpha=0.18)
    ax.plot(grid, m, color=labplot.PALETTE[0], lw=1.6)
    ax.plot(grid, mlhelp.f_true(grid.ravel()), ls="--", color="grey", lw=0.9)
    ax.scatter(x[idx], y[idx], s=14, color="black", zorder=3)
    ax.set_title("%d points" % n)
    ax.set_xlabel("x")
axs[0].set_ylabel("f(x)")
axs[0].set_ylim(-2.6, 2.6)
print(labplot.save(fig, "lab06_gp_points"))

lengths = np.geomspace(0.01, 2, 60)
lm = [gp.log_marginal(x, y, ell, 1.0, 0.3) for ell in lengths]
print("best length scale on a grid of 60: %.3f (log marginal likelihood %.2f)" % (lengths[int(np.argmax(lm))], max(lm)))
for ell in (0.03, 0.2, 1.0):
    print("length %.2f: log marginal likelihood %.2f" % (ell, gp.log_marginal(x, y, ell, 1.0, 0.3)))

p = labdata.load_release()
Xa, ya, Xv, yv = gp.frames_biscuits(p)
g = gp.fit_gpr(Xa, ya)
print("learnt kernel:", g.kernel_)
mv, sv = g.predict(Xv, return_std=True)
print("validation R squared %.3f; 95%% coverage %.3f" % (g.score(Xv, yv), gp.coverage(yv, mv, sv)))
low = Xv[:, 0] < np.median(Xv[:, 0])
print("coverage below the median fat (%.1f g): %.3f; above: %.3f" % (
    np.median(Xv[:, 0]), gp.coverage(yv[low], mv[low], sv[low]), gp.coverage(yv[~low], mv[~low], sv[~low])))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].semilogx(lengths, lm)
axs[0].set_xlabel("length scale (log scale)")
axs[0].set_ylabel("log marginal likelihood")
axs[0].set_title("too wiggly, too smooth, and between")
fg = np.linspace(0, 40, 300).reshape(-1, 1)
mf, sf = g.predict(fg, return_std=True)
axs[1].scatter(Xa[:, 0], ya, s=5, color="#bbbbbb", label="products to fit")
axs[1].scatter(Xv[:, 0], yv, s=7, color="black", label="products to validate")
axs[1].plot(fg, mf, color=labplot.PALETTE[0], lw=1.8, label="GP mean")
axs[1].fill_between(fg.ravel(), mf - 1.96 * sf, mf + 1.96 * sf, color=labplot.PALETTE[0], alpha=0.18, label="95% band")
axs[1].plot([0, 40], [0, 40], ls=":", color="grey", lw=0.8)
axs[1].set_xlim(0, 40)
axs[1].set_ylim(-2, 30)
axs[1].set_xlabel("fat (g per 100 g)")
axs[1].set_ylabel("saturated fat (g per 100 g)")
axs[1].set_title("biscuits and cakes")
axs[1].legend(fontsize=7)
print(labplot.save(fig, "lab06_biscuits"))
