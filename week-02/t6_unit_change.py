# T6 demonstration: a data problem that gives no error message.
# The model is trained with LIMIT_BAL in NT dollars. Then the same test customers are
# scored again, but with LIMIT_BAL given in thousands of NT dollars (as a changed data
# extract might deliver it).
import pandas as pd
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

model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(X_train, y_train)

X_changed = X_test.copy()
X_changed["LIMIT_BAL"] = X_changed["LIMIT_BAL"] / 1000

for label, X in [("Correct data (NT dollars)", X_test),
                 ("Changed data (thousands)", X_changed)]:
    prob = model.predict_proba(X)[:, 1]
    print(f"{label}: mean probability {prob.mean():.3f}, "
          f"customers flagged {(prob >= 0.5).sum()}, ROC AUC {roc_auc_score(y_test, prob):.3f}")
