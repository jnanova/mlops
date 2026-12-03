# T9 demonstration (part 1): train two Lab 2 models and save them to files.
import joblib
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
features = [c for c in df.columns if c not in ("ID", "default")]
X_train, X_test, y_train, y_test = train_test_split(
    df[features], df["default"], test_size=0.2, stratify=df["default"], random_state=42)

lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X_train, y_train)
gb = HistGradientBoostingClassifier(random_state=42).fit(X_train, y_train)
joblib.dump(lr, "lr_model.joblib")
joblib.dump(gb, "gb_model.joblib")
print(f"Saved with scikit-learn {sklearn.__version__}")
first = X_test.iloc[[0]]
print(f"Logistic regression, first test customer: {lr.predict_proba(first)[0, 1]:.6f}")
print(f"Gradient boosting, first test customer:   {gb.predict_proba(first)[0, 1]:.6f}")
