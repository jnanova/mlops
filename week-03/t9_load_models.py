# T9 demonstration (part 2): load the saved models and score the same customer.
import joblib
import pandas as pd
import sklearn
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
features = [c for c in df.columns if c not in ("ID", "default")]
X_train, X_test, y_train, y_test = train_test_split(
    df[features], df["default"], test_size=0.2, stratify=df["default"], random_state=42)
first = X_test.iloc[[0]]

print(f"Loading with scikit-learn {sklearn.__version__}")
lr = joblib.load("lr_model.joblib")
print(f"Logistic regression, first test customer: {lr.predict_proba(first)[0, 1]:.6f}")
gb = joblib.load("gb_model.joblib")
print(f"Gradient boosting, first test customer:   {gb.predict_proba(first)[0, 1]:.6f}")
