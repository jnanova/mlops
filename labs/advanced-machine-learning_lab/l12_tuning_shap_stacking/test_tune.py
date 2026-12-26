"""Tests of tune.py (Lab 12). Run: make test (or python3 test_tune.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import tune as T  # noqa: E402

p, ing = labdata.load_release(), labdata.load_release("ingredients")

# 12.1
toy = pd.DataFrame({"code": ["a", "a", "b", "c"], "rank": [1, 2, 1, 1], "percent": np.nan,
                    "ingredient": ["refined palm oil", "sugar", "peanut butter", "water"]})
f = T.oil_flags(pd.Series(["a", "b", "c", "d"], index=[10, 11, 12, 13]), toy)
check(list(f.index) == [10, 11, 12, 13], "the index of codes is kept")
check_eq(list(f["has_list"]), [1, 1, 1, 0], "has_list: d has no ingredient list")
check_eq(list(f["oil_palm"]), [1, 0, 0, 0], "palm oil found in a")
check_eq(list(f["oil_groundnut"]), [0, 1, 0, 0], "peanut counts as groundnut")
check_eq(list(f["oil_ghee_butter"]), [0, 1, 0, 0], "peanut butter also matches butter (a known false hit)")
check_eq(sorted(c for c in f.columns if c.startswith("oil_")), sorted("oil_" + k for k in T.OILS), "one column per oil")

A, ya, V, yv, X, yt = T.frames(p, ing)
check_eq((len(A), len(V), len(X)), (4801, 1601, 1680), "the split of Lab 11 and the locked test set")
check(not set(A.index) & set(X.index), "no test product in A")
check(0.6 < A["has_list"].mean() < 0.75, "about two products in three have an ingredient list")
FA, FV = T.features(A), T.features(V)

# 12.2
o = T.oils_table(A, ya, V, yv)
check(abs(o["nutrients only"] - 0.673) < 0.01, "without the oils: the R squared of Lab 11 (0.673)")
check(o["nutrients and oil flags"] > o["nutrients only"] + 0.1, "the oil flags add more than 0.1")

# 12.3
c = T.cv_table(FA, ya, A["brand"])
check(c["KFold, shuffled"] > c["GroupKFold by brand"] + 0.02, "shuffled folds look better: brands sit on both sides")

# 12.4
rs = T.search(FA, ya, A["brand"], n_iter=3)
check_eq(len(rs.cv_results_["params"]), 3, "three settings tried")
check(set(rs.best_params_) == set(T.SPACE), "every setting of SPACE chosen")
check(rs.best_score_ > 0.75, "the best setting scores above 0.75 under folds by brand")

# 12.5
m = T.monotone_fit(FA, ya)
grid = np.linspace(0, 100, 21)
ice = T.sweep(m, FV.iloc[:200], "fat", grid)
check(np.all(np.diff(ice, axis=1) >= -1e-9), "with the constraint every curve rises with fat (or stays flat)")
free = T.sweep(T.monotone_fit(FA, ya, None), FV.iloc[:200], "fat", grid)
check(np.any(np.diff(free, axis=1) < -1e-6), "without a constraint on fat some curve falls")
check(m.score(FV, yv) > 0.78, "the constrained model is still good")

# 12.6
S, base, gap = T.shap_values(m, FV)
check_eq(S.shape, FV.shape, "one SHAP value per row and column")
check(gap < 1e-6, "local accuracy: base + the SHAP values of a row = its prediction")
check(abs(base - m.predict(FA).mean()) < 0.5, "the base value is near the mean prediction on the training rows")
check(int(np.argmax(np.abs(S).mean(axis=0))) == list(FV.columns).index("fat"), "fat matters most")

report("test_tune")
