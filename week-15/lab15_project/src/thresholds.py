"""Lab 2, Exercise 1: how the threshold changes precision and recall."""
import joblib

from data import load_data, split_data
from metrics import compute_metrics

X_train, X_test, y_train, y_test = split_data(load_data())
model = joblib.load("models/gradient_boosting.joblib")
y_prob = model.predict_proba(X_test)[:, 1]

for threshold in [0.3, 0.5, 0.7]:
    m = compute_metrics(y_test, y_prob, threshold=threshold)
    flagged = int((y_prob >= threshold).sum())
    print(f"Threshold {threshold}: customers flagged {flagged}, "
          f"precision {m['precision']:.3f}, recall {m['recall']:.3f}")
