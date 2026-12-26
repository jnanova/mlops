"""show_shrink.py (Lab 8): the ridge and lasso paths, and the three models on 200 products."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import warnings  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.exceptions import ConvergenceWarning  # noqa: E402
from sklearn.linear_model import lasso_path  # noqa: E402
from sklearn.preprocessing import PolynomialFeatures, StandardScaler  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import shrink as S  # noqa: E402

labplot.setup()
p = labdata.load_release()
small, valid = S.frames(p, 200)
# for the picture: the six numbers and their squares (27 features), so that the paths can be told apart
poly = PolynomialFeatures(2, include_bias=False).fit(small[S.FEATURES])
Z = StandardScaler().fit_transform(poly.transform(small[S.FEATURES]))
y = small["saturated_fat"].to_numpy()
alphas = np.logspace(-2, 5, 60)
path = S.ridge_path(Z, y, alphas)
with warnings.catch_warnings():
    warnings.simplefilter("ignore", ConvergenceWarning)
    la, lc, _ = lasso_path(Z, y - y.mean(), alphas=np.logspace(-3, 1.2, 60), max_iter=50000)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6))
names = poly.get_feature_names_out(S.FEATURES)
top = set(np.argsort(-np.abs(lc[:, len(la) // 2]))[:4])
for j in range(Z.shape[1]):
    col = labplot.PALETTE[sorted(top).index(j)] if j in top else "#bbbbbb"
    axs[0].plot(alphas, path[:, j], color=col, lw=1.4 if j in top else 0.8)
    axs[1].plot(la, lc[j], color=col, lw=1.4 if j in top else 0.8, label=names[j] if j in top else None)
for ax, t in zip(axs, ("ridge: every weight shrinks", "lasso: weights reach zero one by one")):
    ax.set_xscale("log")
    ax.axhline(0, color="black", lw=0.6)
    ax.set_title(t)
    ax.set_xlabel("penalty alpha (log scale)")
axs[0].set_ylabel("weight (standardised features)")
axs[1].legend(fontsize=7)
print(labplot.save(fig, "lab08_paths"))
for n in (100, 200, 400, 1000):
    s, v = S.frames(p, n)
    print(n, {k: round(x, 3) for k, x in S.compare_small(s, v, 3).items()})
