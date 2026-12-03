# T26 demonstration: review of the inputs AGE and MARRIAGE (promised in data/README.md, Lab 3).
# The champion's settings (Lab 3: gradient boosting, max_leaf_nodes 7) are trained four times,
# each time with a different list of excluded columns. Run with the Lab 3 environment.
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import recall_score, roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# Groups of test customers. SEX and AGE are used here only to form the groups.
sex = X_test["SEX"].to_numpy()
ages = [(21, 29), (30, 39), (40, 49), (50, 59), (60, 79)]
age_groups = [X_test["AGE"].between(low, high).to_numpy() for low, high in ages]
oldest = age_groups[-1]

settings = [["SEX"], ["SEX", "AGE"], ["SEX", "MARRIAGE"], ["SEX", "AGE", "MARRIAGE"]]
print(f"Test set: {len(X_test)} customers; age 60-79: {oldest.sum()} customers, actual default rate "
      f"{y_test[oldest].mean():.3f}\n")
print(f"{'excluded columns':22s} {'inputs':>6s} {'ROC AUC':>7s} {'recall':>6s} {'flagged':>7s} {'changed':>7s} "
      f"{'60-79 mean prob.':>16s} {'worst age gap':>13s} {'80% age':>7s} {'80% sex':>7s}")
first_flag = None
for excluded in settings:
    model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
    model.fit(X_train.drop(columns=excluded), y_train)
    prob = model.predict_proba(X_test.drop(columns=excluded))[:, 1]
    flag = prob >= 0.5
    if first_flag is None:
        first_flag = flag
    # Calibration by age group: the largest gap between mean predicted probability and actual rate.
    gap = max(abs(prob[g].mean() - y_test[g].mean()) for g in age_groups)
    # 80% rule with "flagged" as the outcome: smallest flag rate divided by largest flag rate.
    age_rates = [flag[g].mean() for g in age_groups]
    sex_rates = [flag[sex == 1].mean(), flag[sex == 2].mean()]
    print(f"{', '.join(excluded):22s} {X_train.shape[1] - len(excluded):6d} {roc_auc_score(y_test, prob):7.3f} "
          f"{recall_score(y_test, flag):6.3f} {flag.sum():7d} {(flag != first_flag).sum():7d} "
          f"{prob[oldest].mean():16.3f} {gap:13.3f} {min(age_rates) / max(age_rates):7.2f} "
          f"{min(sex_rates) / max(sex_rates):7.2f}")
