# T8 demonstration: four explainability methods on our data (textbook, page 27).
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
features = [c for c in df.columns if c not in ("ID", "default")]
X_train, X_test, y_train, y_test = train_test_split(
    df[features], df["default"], test_size=0.2, stratify=df["default"], random_state=42)

gb = HistGradientBoostingClassifier(random_state=42).fit(X_train, y_train)
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)

# 1. Partial dependence: for each value v, set PAY_0 = v for every test customer
#    (all other inputs unchanged) and average the predicted probabilities.
print("1. Partial dependence of the gradient boosting model on PAY_0")
for value in [-2, -1, 0, 1, 2, 3, 4]:
    changed = X_test.copy()
    changed["PAY_0"] = value
    avg = gb.predict_proba(changed)[:, 1].mean()
    print(f"   PAY_0 = {value:2d}: average probability {avg:.3f}")

# 2. Subpopulation analysis: how the model performs for each age group.
print("\n2. Subpopulation analysis by age group (gradient boosting, test set)")
prob = gb.predict_proba(X_test)[:, 1]
groups = pd.cut(X_test["AGE"], bins=[20, 29, 39, 49, 59, 79],
                labels=["21-29", "30-39", "40-49", "50-59", "60-79"])
for g in groups.cat.categories:
    m = (groups == g).to_numpy()
    print(f"   {g}: customers {m.sum():4d}, actual rate {y_test[m].mean():.3f}, "
          f"mean probability {prob[m].mean():.3f}, ROC AUC {roc_auc_score(y_test[m], prob[m]):.3f}")

# 3. Shapley values for one customer, for the logistic regression model.
#    For a linear model (with inputs treated as independent), the Shapley value of input j
#    on the log-odds scale is: coefficient_j * (standardised x_j - mean of standardised x_j
#    over the training data). The training mean of a standardised input is 0.
print("\n3. Shapley values (log-odds) for the first test customer, logistic regression")
scaler, logreg = lr.named_steps["standardscaler"], lr.named_steps["logisticregression"]
x = X_test.iloc[[0]]
z = scaler.transform(x)[0]
contributions = pd.Series(logreg.coef_[0] * z, index=features)
base = logreg.intercept_[0]
top = contributions.reindex(contributions.abs().sort_values(ascending=False).index).head(4)
print(f"   Base value (log-odds when every input is at its training average): {base:.3f}")
for name, value in top.items():
    print(f"   {name:10s} = {x[name].iloc[0]:>8}: {value:+.3f}")
total = base + contributions.sum()
print(f"   Base + all 23 contributions = {total:.3f} -> probability {1 / (1 + np.exp(-total)):.3f}")
print(f"   Model's own probability: {lr.predict_proba(x)[0, 1]:.3f}")

# 4. What-if analysis: change one input for that customer and see the new probability.
print("\n4. What-if analysis for the same customer (gradient boosting)")
for value in [-1, 0, 1, 2, 3]:
    changed = x.copy()
    changed["PAY_0"] = value
    print(f"   if PAY_0 were {value:2d}: probability {gb.predict_proba(changed)[0, 1]:.3f}")
