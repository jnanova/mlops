"""show_xgb.py (Lab 10): the first split by hand and by XGBoost; the curves of an early-stopped model; where the
missing fibre goes; the penalties; three kinds of importance."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import xgboost as xgb  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import xgb_lab as X  # noqa: E402

labplot.setup()
p = labdata.load_release()
Xa, ya, Xv, yv = X.frames(p)
base = float(ya.mean())
g, h = X.grad_hess(ya, np.full(len(ya), base))
print("start: every product predicted %.3f g; G = %.3f, H = %d" % (base, g.sum(), h.sum()))
for col in X.FEATURES[:6]:
    t, gain, wl, wr = X.best_split(Xa[col], g, h, 1.0)
    print("  best split on %-13s at %8.3f: gain %10.1f, leaf weights %7.3f and %7.3f" % (col, t, gain, wl, wr))

Xg, Xs, yg, ys = train_test_split(Xa, ya, test_size=0.2, random_state=1)
m = xgb.XGBRegressor(n_estimators=3000, learning_rate=0.05, max_depth=4, early_stopping_rounds=100, random_state=0,
                     eval_metric="rmse").fit(Xg, yg, eval_set=[(Xg, yg), (Xs, ys)], verbose=False)
ev = m.evals_result()
print("early stopping: best iteration %d (of %d grown); validation R squared %.3f" % (
    m.best_iteration, len(ev["validation_0"]["rmse"]), m.score(Xv, yv)))
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.4))
axs[0].plot(ev["validation_0"]["rmse"], label="part grown on")
axs[0].plot(ev["validation_1"]["rmse"], label="part to stop by")
axs[0].axvline(m.best_iteration, color="grey", ls="--", lw=0.9, label="best iteration")
axs[0].set_xlabel("trees")
axs[0].set_ylabel("RMSE (g per 100 g)")
axs[0].set_title("early stopping")
axs[0].legend(fontsize=8)

full = xgb.XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=4, random_state=0).fit(Xa, ya)
t = full.get_booster().trees_to_dataframe()
fs = t[t["Feature"] == "fibre"]
left = (fs["Missing"] == fs["Yes"]).sum()
print("splits on fibre: %d; missing fibre sent to the side of the smaller values in %d, of the larger in %d" % (
    len(fs), left, len(fs) - left))
print(X.missing_table(Xa, ya, Xv, yv).round(4).to_string())
pt = X.penalty_table(Xa, ya, Xv, yv)
print(pt.round(4).to_string())
lab = ["l%g g%g" % k for k in pt.index]
axs[1].bar(range(len(pt)), pt["leaves"], color=labplot.PALETTE[0])
axs[1].set_xticks(range(len(pt)), lab, rotation=35, fontsize=8)
axs[1].set_ylabel("leaves in 400 trees")
ax2 = axs[1].twinx()
ax2.plot(range(len(pt)), pt["R2"], marker="o", color=labplot.PALETTE[3])
ax2.set_ylabel("validation R squared", color=labplot.PALETTE[3])
ax2.grid(False)
axs[1].set_title("lambda (l) and gamma (g)")
print(labplot.save(fig, "lab10_early_stopping_penalties"))
imp = pd.DataFrame({k: full.get_booster().get_score(importance_type=k) for k in ("weight", "gain", "cover")})
print((imp / imp.sum()).round(3).sort_values("gain", ascending=False).to_string())
