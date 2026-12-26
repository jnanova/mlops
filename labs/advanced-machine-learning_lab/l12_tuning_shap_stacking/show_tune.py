"""show_tune.py (Lab 12): what the oil flags add; folds by brand; a random search; a monotone constraint and its
curves; the SHAP values of one product; a stack; and the one look at the locked test set."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import labplot  # noqa: E402
import tune as T  # noqa: E402

labplot.setup()
p, ing = labdata.load_release(), labdata.load_release("ingredients")
A, ya, V, yv, X, yt = T.frames(p, ing)
print("%d products to fit, %d to validate, %d locked for the test; %.0f%% have an ingredient list" % (
    len(A), len(V), len(X), 100 * A["has_list"].mean()))
print("share of products with each flag:", (A.filter(like="oil_").mean() * 100).round(1).to_dict())
print(T.oils_table(A, ya, V, yv).round(3).to_string())
FA, FV, FT = T.features(A), T.features(V), T.features(X)
print(T.cv_table(FA, ya, A["brand"]).round(3).to_string())

rs = T.search(FA, ya, A["brand"], n_iter=12)
print("best setting:", rs.best_params_)
print("folds by brand %.3f; on V %.3f" % (rs.best_score_, rs.best_estimator_.score(FV, yv)))
res = pd.DataFrame(rs.cv_results_).sort_values("rank_test_score")
print(res[["param_num_leaves", "param_learning_rate", "param_n_estimators", "mean_test_score",
           "std_test_score"]].head(5).round(3).to_string(index=False))
best = rs.best_estimator_.get_params()

free = T.monotone_fit(FA, ya, None, best)        # no constraint
mono = T.monotone_fit(FA, ya, "fat", best)
print("validation R squared: no constraint on fat %.3f, rising in fat %.3f" % (free.score(FV, yv), mono.score(FV, yv)))
grid = np.linspace(0, 100, 51)
rows = FV.iloc[:300]
ice_free, ice_mono = T.sweep(free, rows, "fat", grid), T.sweep(mono, rows, "fat", grid)
falls = lambda c: int((np.diff(c, axis=1) < -1e-6).any(axis=1).sum())  # noqa: E731
print("curves that fall somewhere (of %d): free %d, constrained %d" % (len(rows), falls(ice_free), falls(ice_mono)))

S, base, gap = T.shap_values(mono, FV)
print("SHAP: base value %.3f; largest gap between base + sum and the prediction %.1e" % (base, gap))
imp = pd.Series(np.abs(S).mean(axis=0), index=FV.columns).sort_values(ascending=False)
print("mean |SHAP|:", imp.round(3).head(8).to_dict())
i = int(np.argmax((FV["oil_ghee_butter"] == 1) & (FV["fat"].between(20, 40))))
row = pd.Series(S[i], index=FV.columns)
print("one product (fat %.1f, ghee or butter): prediction %.2f = base %.2f + %s; true %.2f" % (
    FV["fat"].iloc[i], mono.predict(FV.iloc[[i]])[0], base,
    " + ".join("%s %.2f" % kv for kv in row[row.abs().sort_values(ascending=False).index[:4]].items()), yv[i]))

st = T.stack(FA, ya, best)
print("stack on V %.3f; weights %s" % (st.score(FV, yv), dict(zip(["lgbm", "forest", "ridge"],
                                                                     [round(float(c), 3) for c in st.final_estimator_.coef_]))))
cands = {"tuned LightGBM": rs.best_estimator_, "monotone LightGBM": mono, "stack": st}
val = {k: m.score(FV, yv) for k, m in cands.items()}
print("validation R squared:", {k: round(v, 3) for k, v in val.items()})
pick = max(val, key=val.get)
_, r2, mae = T.final_test(cands[pick], FA, ya, FV, yv, FT, yt)
print("chosen by validation: %s. Locked test set, once: R squared %.3f, mean absolute error %.2f g per 100 g" % (
    pick, r2, mae))

fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.6))
axs[1].sharey(axs[0])
for ax, ice, title in [(axs[0], ice_free, "no constraint on fat"), (axs[1], ice_mono, "rising in fat")]:
    for c in ice[:60]:
        ax.plot(grid, c, color=labplot.PALETTE[0], alpha=0.25, lw=0.8)
    ax.plot(grid, ice.mean(axis=0), color=labplot.PALETTE[3], lw=2, label="mean")
    ax.set_xlabel("fat set to (g per 100 g)")
    ax.set_title(title)
axs[0].set_ylabel("predicted saturated fat")
axs[0].legend(fontsize=8)
top = row[row.abs().sort_values(ascending=False).index[:8]][::-1]
axs[2].barh(range(len(top)), top.to_numpy(), color=[labplot.PALETTE[3] if v > 0 else labplot.PALETTE[0]
                                                    for v in top])
axs[2].set_yticks(range(len(top)), top.index, fontsize=8)
axs[2].axvline(0, color="black", lw=0.8)
axs[2].set_xlabel("SHAP value (g per 100 g)")
axs[2].set_title("one product: base %.1f, prediction %.1f" % (base, base + S[i].sum()))
print(labplot.save(fig, "lab12_monotone_shap"))
