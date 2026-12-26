"""show_em.py (Lab 2): EM on the known mixture, round by round; BIC for the energy of the products; the three
components and the products they hold."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import norm  # noqa: E402
from sklearn.mixture import GaussianMixture  # noqa: E402

import em  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402

labplot.setup()
x, z = mlhelp.mixture_1d(600, seed=0)
w0, mu0, sd0 = np.ones(3) / 3, np.array([-1.0, 0.0, 1.0]), np.ones(3)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
grid = np.linspace(-5, 8, 400)
axs[0].hist(x, bins=50, density=True, color="#cccccc", label="data")
for it, colour in [(0, labplot.PALETTE[7]), (2, labplot.PALETTE[1]), (10, labplot.PALETTE[0]), (200, labplot.PALETTE[3])]:
    w, mu, sd, hist = em.em(x, w0, mu0, sd0, it)
    dens = sum(w[k] * norm.pdf(grid, mu[k], sd[k]) for k in range(3))
    axs[0].plot(grid, dens, color=colour, lw=1.6, label="after %d rounds" % it)
    print("round %3d: log-likelihood %9.2f  weights %s  means %s  sds %s" % (
        it, hist[-1], np.round(w, 3), np.round(mu, 3), np.round(sd, 3)))
axs[0].set_xlabel("x")
axs[0].set_ylabel("density")
axs[0].set_title("EM on the known mixture")
axs[0].legend(fontsize=7)
_, _, _, hist = em.em(x, w0, mu0, sd0, 60)
axs[1].plot(range(61), hist, marker=".")
axs[1].set_xlabel("round")
axs[1].set_ylabel("log-likelihood")
axs[1].set_title("it never falls")
print(labplot.save(fig, "lab02_em_rounds"))
print("truth:              weights %s  means %s  sds %s" % (mlhelp.MIX_W, mlhelp.MIX_MU, mlhelp.MIX_SD))

p = labdata.load_release()
tr = labdata.split(p)[0]
e = tr["energy_kcal"].to_numpy()
b = em.bic_table(e, range(1, 9))
print(b.round(0).astype(int).to_string())
g = GaussianMixture(3, n_init=5, random_state=0).fit(e.reshape(-1, 1))
order = np.argsort(g.means_.ravel())
print("components (kcal per 100 g): means %s  sds %s  weights %s" % (
    np.round(g.means_.ravel()[order], 1), np.round(np.sqrt(g.covariances_.ravel()[order]), 1),
    np.round(g.weights_[order], 3)))
lab = np.argsort(order)[g.predict(e.reshape(-1, 1))]
groups = tr["food_group"].astype(object).fillna("(no group)")
for k in range(3):
    top = groups[lab == k].value_counts().head(3)
    print("component %d: %5d products; most common groups: %s" % (k + 1, (lab == k).sum(),
          ", ".join("%s %d" % (i, v) for i, v in top.items())))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].plot(b.index, b["BIC"], marker="o", label="BIC")
axs[0].plot(b.index, b["AIC"], marker="s", label="AIC")
axs[0].set_xlabel("number of components k")
axs[0].set_ylabel("criterion (lower is better)")
axs[0].set_title("how many kinds of energy?")
axs[0].legend()
grid = np.linspace(0, 920, 500)
axs[1].hist(e, bins=60, density=True, color="#cccccc")
for j, k in enumerate(order):
    axs[1].plot(grid, g.weights_[k] * norm.pdf(grid, g.means_[k, 0], np.sqrt(g.covariances_[k, 0, 0])),
                color=labplot.PALETTE[j], lw=1.8, label="component %d" % (j + 1))
axs[1].set_xlabel("energy (kcal per 100 g)")
axs[1].set_ylabel("density")
axs[1].set_title("three components: drinks, foods, fats")
axs[1].legend(fontsize=8)
print(labplot.save(fig, "lab02_energy_mixture"))
