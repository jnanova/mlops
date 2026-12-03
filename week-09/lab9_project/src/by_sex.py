"""Lab 2, Exercise 2: compare the gradient boosting model's results for men and women."""
import joblib

from data import load_data, split_data
from metrics import compute_metrics

X_train, X_test, y_train, y_test = split_data(load_data())
model = joblib.load("models/gradient_boosting.joblib")
y_prob = model.predict_proba(X_test)[:, 1]

for code, label in [(1, "male"), (2, "female")]:
    in_group = (X_test["SEX"] == code).to_numpy()
    m = compute_metrics(y_test[in_group], y_prob[in_group])
    print(f"{label:6s}: customers {in_group.sum()}, actual default rate {y_test[in_group].mean():.3f}, "
          f"mean predicted probability {y_prob[in_group].mean():.3f}, recall {m['recall']:.3f}")
