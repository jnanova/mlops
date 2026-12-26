"""show_bayes.py (Lab 4): brand shares with their intervals; shrinkage checked on held-out products; lines drawn
from the posterior as data arrive; the energy factors with 10, 30 and all the products."""
import os
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import beta as beta_dist  # noqa: E402

import bayes  # noqa: E402
import labdata  # noqa: E402
import labplot  # noqa: E402

labplot.setup()
p = labdata.load_release()
t = bayes.brand_table(p)
a, b = bayes.fit_prior(t)
s = bayes.shrink(t, a, b)
print("%d brands; prior Beta(%.3f, %.3f), mean %.3f" % (len(t), a, b, a / (a + b)))
print("brands with 1 product: %d; with 5 or more: %d" % ((t["n"] == 1).sum(), (t["n"] >= 5).sum()))
show = s.sort_values("n", ascending=False).iloc[[0, 5, 40]]
show = s.loc[list(show.index) + [s[(s["n"] == 1) & (s["k"] == 1) & s.index.str.isalpha()].index[0]]]
for brand, r in show.iterrows():
    q = bayes.beta_posterior(r["k"], r["n"], a, b)
    print("%-22s n %3d  k %3d  raw %.3f  posterior mean %.3f  95%% interval %.3f to %.3f" % (
        brand, r["n"], r["k"], r["raw"], q["mean"], q["lo"], q["hi"]))

# shrinkage, checked: learn from half of each brand's products, predict the share in the other half
tr = labdata.split(p)[0]
d = tr[tr["nova_group"].notna() & tr["brand_key"].notna()].copy()
d["half"] = d["code"].map(lambda c: zlib.crc32(("half" + c).encode()) % 2)
d["k"] = (d["nova_group"] == 4).astype(int)
A = d[d["half"] == 0].groupby("brand_key").agg(n=("code", "size"), k=("k", "sum"))
B = d[d["half"] == 1].groupby("brand_key").agg(n=("code", "size"), k=("k", "sum"))
aA, bA = bayes.fit_prior(A)
j = bayes.shrink(A, aA, bA).join(B, rsuffix="_other", how="inner")
target = j["k_other"] / j["n_other"]
for name, est in [("raw share", j["raw"]), ("shrunk share", j["shrunk"]), ("one share for all", A["k"].sum() / A["n"].sum())]:
    print("%-18s mean squared error on the other half: %.4f" % (name, np.average((est - target) ** 2, weights=j["n_other"])))

fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
g = np.linspace(0.001, 0.999, 400)
axs[0].plot(g, beta_dist.pdf(g, a, b), color="grey", ls="--", label="prior Beta(%.2f, %.2f)" % (a, b))
for (k, n), colour in zip([(1, 1), (3, 4), (30, 40)], labplot.PALETTE):
    q = bayes.beta_posterior(k, n, a, b)
    axs[0].plot(g, beta_dist.pdf(g, q["a"], q["b"]), color=colour, label="%d of %d NOVA 4" % (k, n))
axs[0].set_ylim(0, 8)
axs[0].set_xlabel("share of the brand's products that are NOVA 4")
axs[0].set_ylabel("density")
axs[0].set_title("posteriors for three brands")
axs[0].legend(fontsize=7)
jit = np.random.default_rng(0).uniform(-0.15, 0.15, len(s))
axs[1].scatter(s["n"] * np.exp(jit), s["raw"], s=6, color="#bbbbbb", label="raw k / n")
axs[1].scatter(s["n"] * np.exp(jit), s["shrunk"], s=6, color=labplot.PALETTE[0], label="shrunk")
axs[1].axhline(a / (a + b), color="grey", ls="--", lw=0.8)
axs[1].set_xscale("log")
axs[1].set_xlabel("products of the brand (log scale)")
axs[1].set_ylabel("share NOVA 4")
axs[1].set_title("small brands are pulled to the middle")
axs[1].legend(fontsize=7)
print(labplot.save(fig, "lab04_brands"))

# lines drawn from the posterior as points arrive (a known line, y = -0.3 + 0.5 x, noise sd 0.2)
rng = np.random.default_rng(1)
x = rng.uniform(-1, 1, 20)
y = -0.3 + 0.5 * x + rng.normal(0, 0.2, 20)
Phi = np.c_[np.ones(20), x]
fig, axs = plt.subplots(1, 4, figsize=(11.0, 2.8), sharey=True)
grid = np.linspace(-1, 1, 50)
for ax, n in zip(axs, [0, 1, 2, 20]):
    m, S = bayes.blr_posterior(Phi[:n], y[:n], alpha=2.0, beta=25.0)
    for w in rng.multivariate_normal(m, S, 8):
        ax.plot(grid, w[0] + w[1] * grid, color=labplot.PALETTE[3], lw=0.8, alpha=0.8)
    mu, sd = bayes.blr_predict(m, S, 25.0, np.c_[np.ones(50), grid])
    ax.fill_between(grid, mu - 2 * sd, mu + 2 * sd, color=labplot.PALETTE[0], alpha=0.15)
    ax.scatter(x[:n], y[:n], s=14, color="black", zorder=3)
    ax.plot(grid, -0.3 + 0.5 * grid, color="black", ls="--", lw=0.8)
    ax.set_title("%d points" % n)
    ax.set_xlabel("x")
    ax.set_ylim(-1.6, 1.0)
axs[0].set_ylabel("y")
print(labplot.save(fig, "lab04_posterior_lines"))

for n in (10, 30, None):
    f, model = bayes.energy_factors(p, n, seed=0)
    print("%-5s products: fat %.3f +- %.3f, carbohydrates %.3f +- %.3f, protein %.3f +- %.3f; noise sd %.1f kcal" % (
        "all" if n is None else n, f.loc["fat", "factor"], f.loc["fat", "sd"], f.loc["carbohydrates", "factor"],
        f.loc["carbohydrates", "sd"], f.loc["protein", "factor"], f.loc["protein", "sd"], 1 / np.sqrt(model.alpha_)))
