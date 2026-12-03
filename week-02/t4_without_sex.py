# T4 demonstration: removing the SEX column does not make predictions equal for men and women.
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})

# Inputs: every column except ID, the target, and SEX
features = [c for c in df.columns if c not in ("ID", "default", "SEX")]

train, test = train_test_split(df, test_size=0.2, stratify=df["default"], random_state=42)

model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
model.fit(train[features], train["default"])

test = test.copy()
test["predicted_probability"] = model.predict_proba(test[features])[:, 1]

summary = test.groupby("SEX").agg(
    customers=("default", "size"),
    actual_default_rate=("default", "mean"),
    mean_predicted_probability=("predicted_probability", "mean"),
)
print(summary.round(3))
