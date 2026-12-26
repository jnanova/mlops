"""show_curves.py (Lab 7): the bias-variance trade-off, learning curves of two models, a validation curve."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.linear_model import LinearRegression  # noqa: E402
from sklearn.neighbors import KNeighborsRegressor  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import mlhelp  # noqa: E402
import curves as C  # noqa: E402

labplot.setup()
t = C.bv_table(range(1, 10))
print(t.round(4).to_string())
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.5))
ax = axs[0]
ax.plot(t.index, t["bias2"], marker="o", label="bias squared")
ax.plot(t.index, t["variance"], marker="s", label="variance")
ax.plot(t.index, t["total"], marker="^", color="black", label="sum")
ax.set_yscale("log")
ax.set_xlabel("degree of the polynomial")
ax.set_ylabel("mean over x (log scale)")
ax.set_title("bias squared and variance, 200 training sets")
ax.legend()
ax = axs[1]
for i in range(25):
    m = C.poly_model(9).fit(*mlhelp.curve(20, 0.3, seed=i))
    ax.plot(C.GRID, m.predict(C.GRID), color=labplot.PALETTE[0], alpha=0.25, lw=1)
ax.plot(C.GRID, mlhelp.f_true(C.GRID), color="black", lw=2)
ax.set_ylim(-2.2, 2.2)
ax.set_xlabel("x")
ax.set_title("degree 9 fitted to 25 training sets")
print(labplot.save(fig, "lab07_bias_variance"))
cols = ["fat", "carbohydrates", "sugars", "protein", "salt"]
d = labdata.complete(labdata.split(labdata.load_release())[0], cols + ["saturated_fat"])
X, y = d[cols], d["saturated_fat"]
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4), sharey=True)
sizes = np.linspace(0.05, 1.0, 10)
for ax, (name, m) in zip(axs[:2], (("linear regression", LinearRegression()),
                                   ("1 nearest neighbour", make_pipeline(StandardScaler(), KNeighborsRegressor(1))))):
    lc = C.learning(m, X, y, sizes)
    ax.plot(lc["size"], lc["train"], marker="o", label="training")
    ax.plot(lc["size"], lc["valid"], marker="s", label="validation")
    ax.set_title(name)
    ax.set_xlabel("training products")
    print(name, C.diagnose(lc["train"].iloc[-1], lc["valid"].iloc[-1], 5.0))
axs[0].set_ylabel("RMSE of saturated fat (g)")
axs[0].legend()
v = C.validation(make_pipeline(StandardScaler(), KNeighborsRegressor()), X, y, "kneighborsregressor__n_neighbors",
                 [1, 2, 3, 5, 8, 12, 20, 35, 60, 100, 200])
ax = axs[2]
ax.plot(v["value"], v["train"], marker="o", label="training")
ax.plot(v["value"], v["valid"], marker="s", label="validation")
ax.set_xscale("log")
ax.set_xlabel("k (log scale)")
ax.set_title("k-NN: validation curve")
print(labplot.save(fig, "lab07_learning_validation"))
