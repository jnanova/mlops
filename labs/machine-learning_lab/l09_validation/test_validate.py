"""Tests of validate.py (Lab 9). Run: make test (or python3 test_validate.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
from sklearn.model_selection import KFold, StratifiedKFold  # noqa: E402
from sklearn.neighbors import KNeighborsClassifier  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import validate as V  # noqa: E402

X, y, g = V.frames(labdata.load_release())
check_eq(len(X), 3874, "the training products of Lab 5")
knn1 = make_pipeline(StandardScaler(), KNeighborsClassifier(1))

# 9.1
s = V.cv_scores(knn1, X, y, KFold(5, shuffle=True, random_state=0))
check_eq(len(s), 5, "five folds, five scores")
check(0.7 < s.mean() < 0.9 and s.std() > 0.002, "a mean, and a spread from fold to fold")

# 9.2
rare = (np.arange(len(y)) % 10 == 0).astype(int)[np.argsort(np.random.default_rng(0).random(len(y)))]
plain = V.fold_shares(rare, KFold(10))
strat = V.fold_shares(rare, StratifiedKFold(10))
check(np.ptp(strat) < 0.01, "stratified folds: the same share of the rare class in each")
check(np.ptp(plain) > np.ptp(strat), "plain folds: the share wanders")

# 9.3
gv = V.grouped_vs_random(knn1, X, y, g)
check(gv["random"] > gv["grouped"] + 0.01, "random folds flatter 1-NN: a brand's other products are in training")

# 9.4
lk = V.leak_by_selection()
check(lk["outside"] > 0.75, "features chosen on all rows: high accuracy on pure noise")
check(abs(lk["inside"] - 0.5) < 0.15, "chosen inside each fold: about a coin toss, the truth")

# 9.5
gs = V.grid_search(X, y)
check_eq(len(gs.cv_results_["params"]), 14, "7 x 2 settings tried")
check(gs.best_params_["kneighborsclassifier__n_neighbors"] <= 15, "a small k wins")
check(gs.best_score_ > 0.8, "best mean accuracy above 0.8")

# 9.6
rs = V.random_search(X, y)
Cs = np.array(rs.cv_results_["param_logisticregression__C"], dtype=float)
check_eq(len(Cs), 20, "20 values of C")
check(Cs.min() < 0.01 and Cs.max() > 100, "spread over six powers of ten")
check(rs.best_score_ < gs.best_score_, "the linear model stays behind k-NN on this task")

# 9.7
ns = V.nested(X, y)
check_eq(len(ns), 5, "five outer scores")
check(ns.mean() <= gs.best_score_ + 0.005, "the nested estimate is not above the search's own best score")
report("test_validate")
