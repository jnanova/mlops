"""Tests of features.py (Lab 12). Run: make test (or python3 test_features.py)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import features as F  # noqa: E402

p = labdata.load_release()
a = labdata.load_release("additives")

# 12.1
c = F.additive_classes(a)
check(c.index.is_unique and c.map(len).min() >= 1, "one non-empty list per product with additives")
check(all(lst == sorted(set(lst)) for lst in c.head(200)), "sorted, no repeats")
check_eq(c.map(len).max(), int(a.dropna(subset=["additive_class"]).groupby("code")["additive_class"].nunique().max()),
         "as many classes as the product has")

# 12.2
toy = pd.Series([["colour", "emulsifier"], [], ["colour"]], index=[10, 11, 12])
m = F.multi_hot(toy, 1)
check_eq(list(m.columns), ["add_colour", "add_emulsifier"], "one column per class")
check_eq(m.loc[11].sum(), 0, "an empty list: all zeros")
check_eq(list(F.multi_hot(toy, 2).columns), ["add_colour"], "min_count drops rare classes")

train, test, add_cols = F.build_table(p, a)
check_eq(len(train) + len(test), 5758, "the products with a NOVA group")
check(len(add_cols) >= 8, "the common additive classes")
tr, va = train_test_split(train, test_size=0.25, stratify=train["y"], random_state=0)

# 12.3
pre = F.preprocessor(["nutrients", "group", "count", "additives", "brand"], add_cols).fit(tr, tr["y"])
Z = pre.transform(va)
names = list(pre.get_feature_names_out())
check_eq(Z.shape[1], len(names), "one name per column")
check(not np.isnan(np.asarray(Z, dtype=float)).any(), "no gaps left: imputed inside the pipeline")
check(any(n.startswith("nutrients__missingindicator") for n in names), "indicator columns for imputed gaps")
check(any(n.startswith("group__food_group_") for n in names), "one-hot columns of the food group")
check(sum(n.startswith("brand__") for n in names) == 1, "the brand as one target-encoded column")

# 12.4
auc = F.ladder(tr, va, add_cols)
check_eq(len(auc), 5, "five rungs")
check(auc[2] > auc[0] + 0.1, "the number of additives lifts the AUC a lot")
check(auc[3] > 0.95, "with the additive classes, above 0.95")

# 12.5
kept = F.selected_features(tr, add_cols)
check(5 <= len(kept) < 40, "the L1 penalty keeps a handful")
check("count__additives_n" in kept, "the number of additives is kept")

# 12.6
model = make_pipeline(F.preprocessor(F.LADDER[3], add_cols), LogisticRegression(max_iter=3000)).fit(tr, tr["y"])
with tempfile.TemporaryDirectory() as d:
    back = F.save_and_load(model, os.path.join(d, "nova.joblib"))
    check(os.path.getsize(os.path.join(d, "nova.joblib")) > 1000, "a file was written")
check(np.array_equal(back.predict_proba(va), model.predict_proba(va)), "the loaded model predicts the same")
report("test_features")
