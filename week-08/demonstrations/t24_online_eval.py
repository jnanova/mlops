"""T24 demonstration: champion/challenger (paired t-test) against A/B testing (unpaired t-test).

The champion has the settings of the Lab 3 champion (gradient boosting, small trees); the challenger is the
Lab 3 random forest. Both are trained on the 24,000 training customers. The 6,000 test customers play the
part of the live requests whose outcomes became known, in a random order of arrival. The score of one
prediction is its log loss: -log(p) for a customer who defaulted, -log(1 - p) for one who did not, where p is
the predicted probability of default (smaller is better).
Champion/challenger: both models score the same customers, and a paired t-test compares them.
A/B test: half of the customers go to each model (at random), and an unpaired t-test compares them.
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import numpy as np
import pandas as pd
from scipy.stats import ttest_ind, ttest_rel
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

champion = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
challenger = RandomForestClassifier(n_estimators=100, min_samples_leaf=10, n_jobs=-1, random_state=42)
y_true = y_test.to_numpy()
loss = {}
for name, model in (("champion", champion), ("challenger", challenger)):
    p = model.fit(X_train, y_train).predict_proba(X_test)[:, 1]
    loss[name] = np.where(y_true == 1, -np.log(p), -np.log(1 - p))
    assert np.isfinite(loss[name]).all()          # no probability of exactly 0 or 1
    print(f"{name:10s}: mean log loss on the 6,000 test customers {loss[name].mean():.4f}")
diff = loss["champion"] - loss["challenger"]
print(f"standard deviation of the log loss of one customer (champion): {loss['champion'].std():.3f}")
print(f"standard deviation of the difference between the two models for the same customer: {diff.std():.3f}")
print()

rng = np.random.default_rng(42)
order = rng.permutation(len(y_true))          # the order in which the requests arrive
print("              champion/challenger (paired)     A/B test (unpaired)")
print("customers     difference of means  p-value     difference of means  p-value")
for n in [500, 1000, 2000, 4000, 6000]:
    rows = order[:n]
    a, b = loss["champion"][rows], loss["challenger"][rows]
    paired = ttest_rel(a, b).pvalue
    half = n // 2                              # A/B: the first half to the champion, the other half to the challenger
    a_ab, b_ab = loss["champion"][rows[:half]], loss["challenger"][rows[half:]]
    unpaired = ttest_ind(a_ab, b_ab, equal_var=False).pvalue
    print(f"{n:>9,}     {a.mean() - b.mean():>19.4f}  {paired:>7.4f}     {a_ab.mean() - b_ab.mean():>19.4f}  {unpaired:>7.4f}")
print("(difference of means: champion minus challenger; a negative value means that the champion is better)")
