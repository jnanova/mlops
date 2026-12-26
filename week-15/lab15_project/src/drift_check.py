"""Check the customers in the prediction log for drift: rows 5 and 6 of the monitoring plan (T38).

Row 5 (inputs): for each input, the PSI of the logged customers against the training customers (for one
input the PSI is also called CSI, T30), and a test: Kolmogorov-Smirnov for numeric inputs, chi-squared for
category inputs (T24). Then a domain classifier tries to tell the logged customers from the training
customers, using all inputs together (T24).
Row 6 (scores): the PSI of the logged probabilities against the probabilities of the test customers, and
the share of logged customers who were flagged.

Usage (from the project folder):
    python src/drift_check.py LOG_FILE [--start TIME] [--end TIME]
LOG_FILE is a copy of logs/predictions.jsonl. TIME is a time in UTC, written as in the log, for example
2026-11-08T10:15:00. Only the lines with START <= time < END are checked.
"""
import argparse
import json

import joblib
import numpy as np
import pandas as pd
import yaml
from scipy.stats import chisquare, ks_2samp
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from data import load_data, split_data

NUMERIC = ["LIMIT_BAL", "AGE"] + [f"BILL_AMT{i}" for i in range(1, 7)] + [f"PAY_AMT{i}" for i in range(1, 7)]
CATEGORY = ["EDUCATION", "MARRIAGE", "PAY_0"] + [f"PAY_{i}" for i in range(2, 7)]
IMPORTANT = ["PAY_0", "LIMIT_BAL", "PAY_2"]       # the inputs named in row 5 of the plan (T38)
WARNING_PSI, ACTION_PSI = 0.10, 0.25               # the rule of thumb of T30
WARNING_DOMAIN_AUC = 0.60
FLAGGED_LOW, FLAGGED_HIGH = 0.09, 0.15             # the share flagged on the test set was 12.0%
SMALLEST_SHARE = 0.0001                            # used for an empty bin, so that the logarithm exists


def groups(column, values):
    """The groups of a category input (rare codes are joined), as in T24."""
    if column == "EDUCATION":      # 1 graduate school, 2 university, 3 high school, 0 other codes
        return values.where(values.isin([1, 2, 3]), 0)
    if column == "MARRIAGE":       # 1 married, 2 single, 0 other codes
        return values.where(values.isin([1, 2]), 0)
    return values.clip(upper=1)    # PAY_x: -2, -1, 0, and 1 for "late by one month or more"


def shares(values, bins):
    """The share of the values in each bin."""
    counts = pd.Series(pd.cut(values, bins)).value_counts(sort=False)
    return (counts / len(values)).to_numpy()


def psi(reference, new, bins=10):
    """The population stability index of T30, with the bins cut at the deciles of the reference values.

    An empty bin gets the share SMALLEST_SHARE instead of 0, so that the logarithm exists.
    """
    reference, new = np.asarray(reference, dtype=float), np.asarray(new, dtype=float)
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)[1:-1]))
    edges = np.concatenate([[-np.inf], edges, [np.inf]])
    ref, cur = shares(reference, edges), shares(new, edges)
    ref, cur = np.maximum(ref, SMALLEST_SHARE), np.maximum(cur, SMALLEST_SHARE)
    return float(np.sum((cur - ref) * np.log(cur / ref)))


def psi_groups(reference, new):
    """The PSI over the groups of a category input (one bin per group)."""
    ref = reference.value_counts(normalize=True)
    cur = new.value_counts(normalize=True).reindex(ref.index, fill_value=0)
    ref, cur = np.maximum(ref.to_numpy(), SMALLEST_SHARE), np.maximum(cur.to_numpy(), SMALLEST_SHARE)
    return float(np.sum((cur - ref) * np.log(cur / ref)))


def chi_squared(reference, new):
    """The p-value of the chi-squared test of T24, or None if an expected count is below 5."""
    ref_shares = reference.value_counts(normalize=True).sort_index()
    observed = new.value_counts().reindex(ref_shares.index, fill_value=0)
    expected = ref_shares * len(new)
    if expected.min() < 5:          # a condition of the chi-squared test
        return None
    return float(chisquare(observed, expected).pvalue)


def read_log(path, start=None, end=None):
    """Read a prediction log (one JSON record per line) and keep the lines with start <= time < end."""
    with open(path) as f:
        log = pd.DataFrame([json.loads(line) for line in f if line.strip()])
    times = pd.to_datetime(log["time"], format="ISO8601", utc=True)
    keep = pd.Series(True, index=log.index)
    if start is not None:
        keep &= times >= utc_time(start)
    if end is not None:
        keep &= times < utc_time(end)
    return log[keep].reset_index(drop=True)


def utc_time(text):
    """A time written as in the log, with or without "+00:00" at the end; a time without it is taken as UTC."""
    t = pd.Timestamp(text)
    return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")


def domain_classifier(reference, new):
    """ROC AUC of a model that tells the new customers (1) from the reference customers (0), and the
    three inputs that help it most (permutation importance), as in T24."""
    both = pd.concat([reference, new])
    origin = np.r_[np.zeros(len(reference)), np.ones(len(new))]
    D_fit, D_check, o_fit, o_check = train_test_split(both, origin, test_size=0.3, stratify=origin, random_state=42)
    domain = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
    domain.fit(D_fit, o_fit)
    auc = roc_auc_score(o_check, domain.predict_proba(D_check)[:, 1])
    imp = permutation_importance(domain, D_check, o_check, scoring="roc_auc", n_repeats=5, random_state=42)
    top = pd.Series(imp.importances_mean, index=both.columns).sort_values(ascending=False).head(3)
    return auc, top


def level(value, warning, action=None):
    """'ACTION', 'warning' or 'ok' for a value and its thresholds."""
    if action is not None and value > action:
        return "ACTION"
    return "warning" if value >= warning else "ok"


def show_p(p):
    if p is None:
        return "not tested"
    return "below 0.001" if p < 0.001 else f"{p:.3f}"


def main():
    parser = argparse.ArgumentParser(description="Check the customers in the prediction log for drift (T38).")
    parser.add_argument("log_file")
    parser.add_argument("--start", help="first time to check, in UTC, for example 2026-11-08T10:15:00")
    parser.add_argument("--end", help="time after the last line to check, in UTC")
    args = parser.parse_args()

    with open("config.yaml") as f:
        config = yaml.safe_load(f)
    df = load_data(config["data"]["path"])
    X_train, X_test, y_train, y_test = split_data(df, test_size=config["split"]["test_size"],
                                                  seed=config["split"]["seed"])
    model = joblib.load("export/model.joblib")
    inputs = list(model.feature_names_in_)
    assert sorted(inputs) == sorted(NUMERIC + CATEGORY), "the model has other inputs than this program knows"
    reference = X_train[inputs]

    log = read_log(args.log_file, args.start, args.end)
    if len(log) == 0:
        raise SystemExit("No lines of the log are in the chosen time span.")
    new = pd.DataFrame(list(log["inputs"]))[inputs]
    print(f"Log lines checked: {len(log)}, from {log['time'].iloc[0]} to {log['time'].iloc[-1]}")
    for (version, commit), n in log.groupby(["model_version", "commit"]).size().items():
        print(f"    model version {version}, commit {commit}: {n} lines")
    if len(log) < 500:
        print("    Fewer than 500 customers: the results below are uncertain (T22).")

    print("\nRow 5, inputs: PSI against the training customers, and a test (a small p-value: probably different)")
    print(f"    {'input':10s} {'PSI':>7s} {'level':>7s}   {'test':18s} {'p-value':>11s}")
    row5 = "ok"
    for column in inputs:
        if column in CATEGORY:
            value = psi_groups(groups(column, reference[column]), groups(column, new[column]))
            test, p = "chi-squared", chi_squared(groups(column, reference[column]), groups(column, new[column]))
        else:
            value = psi(reference[column], new[column])
            test, p = "Kolmogorov-Smirnov", float(ks_2samp(reference[column], new[column]).pvalue)
        this = level(value, WARNING_PSI, ACTION_PSI if column in IMPORTANT else None)
        if this == "ACTION" or (this == "warning" and row5 == "ok"):
            row5 = this
        print(f"    {column:10s} {value:7.4f} {this:>7s}   {test:18s} {show_p(p):>11s}")
    auc, top = domain_classifier(reference, new)
    this = level(auc, WARNING_DOMAIN_AUC)
    if this == "warning" and row5 == "ok":
        row5 = this
    print(f"    Domain classifier: ROC AUC {auc:.3f} ({this}); most useful inputs: "
          + ", ".join(f"{c} ({v:.3f})" for c, v in top.items()))

    print("\nRow 6, scores: the logged probabilities against the probabilities of the test customers")
    test_prob = model.predict_proba(X_test[inputs])[:, 1]
    score_psi = psi(test_prob, log["probability_of_default"])
    flagged = log["predicted_default"].mean()
    row6 = level(score_psi, WARNING_PSI, ACTION_PSI)
    if row6 == "ok" and not FLAGGED_LOW <= flagged <= FLAGGED_HIGH:
        row6 = "warning"
    print(f"    PSI of the scores {score_psi:.4f}; mean probability {log['probability_of_default'].mean():.3f} "
          f"(test customers {test_prob.mean():.3f})")
    print(f"    flagged {log['predicted_default'].sum()} of {len(log)} ({flagged:.1%}; "
          f"test customers {(test_prob >= config['threshold']).mean():.1%}; normal range "
          f"{FLAGGED_LOW:.0%} to {FLAGGED_HIGH:.0%})")

    print(f"\nResult: row 5 {row5}, row 6 {row6}.")
    if row5 == "ok" and row6 == "ok":
        print("No drift found. Nothing to do.")
    else:
        print("Drift found. The data scientist looks for the cause first (T38). Retraining is planned only if the")
        print("performance (row 7, known when the outcomes come) also warns, or reaches its action threshold.")


if __name__ == "__main__":
    main()
