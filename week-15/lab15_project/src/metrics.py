"""Compute the evaluation metrics used in this course."""
import numpy as np
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)

THRESHOLD = 0.5


def compute_metrics(y_true, y_prob, threshold=THRESHOLD):
    """Return a dictionary of metrics.

    y_true: the actual labels (0 or 1).
    y_prob: the predicted probabilities of default (numbers from 0 to 1).
    A customer is predicted as "default" when the probability is >= threshold.
    """
    y_pred = (y_prob >= threshold).astype(int)
    return {
        "roc_auc": roc_auc_score(y_true, y_prob),
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred),
        "f1": f1_score(y_true, y_pred),
    }


if __name__ == "__main__":
    # A small example that you can check by hand.
    y_true = np.array([0, 0, 1, 1])
    y_prob = np.array([0.1, 0.6, 0.4, 0.9])
    for name, value in compute_metrics(y_true, y_prob).items():
        print(f"{name}: {value:.3f}")
