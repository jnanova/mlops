"""Tests of handoff.py (Lab 3). Run: make test (or python3 test_handoff.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import handoff as H  # noqa: E402

p = labdata.load_release()
check_eq(p.shape, (10600, 34), "Release 1: 10,600 products, 34 columns")

# 3.1
m = p["code"].map(H.is_test).astype(bool)
check_eq(int(m.sum()), 2165, "2,165 products in the locked test set")
check(m.equals(p["code"].map(labdata.is_test).astype(bool)), "the same products as labdata.split")
check(H.is_test(p["code"].iloc[0]) == H.is_test(str(p["code"].iloc[0])), "depends on the code only")
train, test = labdata.split(p)

# 3.2
lm = H.energy_model(train)
check(np.allclose(lm.coef_, [9, 4, 4], atol=0.1), "coefficients close to 9, 4, 4 kcal per gram")
check(abs(lm.intercept_) < 5, "a small intercept")

# 3.3 and 3.4
r = H.residuals(lm, train)
check_eq(len(r), len(train), "one residual per product")
check(r.index.equals(train.index), "the index of the data")
check(abs(r.mean()) < 1e-6, "least squares with an intercept: residuals sum to 0")
w = H.worst(train, r, 10)
check_eq(len(w), 10, "ten products")
check_eq(list(w.columns), ["code", "product_name", "energy_kcal", "energy_mismatch", "residual"], "the columns")
check(w["residual"].abs().is_monotonic_decreasing, "largest first")
check(w["energy_mismatch"].mean() >= 0.4,
      "the kJ/kcal flag of the release is far more common among them than its 6% overall")

# 3.5
hm = H.robust_model(train)
check(np.allclose(hm.coef_, [9, 4, 4], atol=0.01), "the Huber loss recovers 9, 4, 4 almost exactly")
check(np.abs(hm.coef_ - [9, 4, 4]).sum() < np.abs(lm.coef_ - [9, 4, 4]).sum(), "closer than least squares")

# 3.6
s = H.test_once(hm, test)
check_eq(sorted(s), ["MAE", "R2", "RMSE"], "three measures")
check(s["R2"] > 0.94 and s["MAE"] < s["RMSE"], "R-squared above 0.94; MAE below RMSE")
report("test_handoff")
