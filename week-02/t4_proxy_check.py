# T4 demonstration, part 2: do the other columns carry information about SEX?
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})

# Part 1: some averages for men (1) and women (2), using all 30,000 customers
summary = pd.DataFrame({
    "customers": df.groupby("SEX").size(),
    "mean_LIMIT_BAL": df.groupby("SEX")["LIMIT_BAL"].mean().round(0),
    "mean_AGE": df.groupby("SEX")["AGE"].mean().round(1),
    "share_married": (df["MARRIAGE"] == 1).groupby(df["SEX"]).mean().round(3),
    "share_late_Sept": (df["PAY_0"] >= 1).groupby(df["SEX"]).mean().round(3),
})
print(summary)

# Part 2: try to predict SEX from the other input columns
features = [c for c in df.columns if c not in ("ID", "default", "SEX")]
is_female = (df["SEX"] == 2).astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    df[features], is_female, test_size=0.2, stratify=is_female, random_state=42)
model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(X_train, y_train)
auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
print(f"\nROC AUC for predicting SEX from the other columns: {auc:.3f}")
