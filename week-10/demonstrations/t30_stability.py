# T30 demonstration: measures of data drift (PSI, CSI, Kolmogorov-Smirnov, Wasserstein) and of performance
# (ROC AUC, Gini, Kolmogorov-Smirnov) for our case. Run with the Lab 3 environment.
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp, wasserstein_distance
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sex_test = df.loc[X_test.index, "SEX"]                 # SEX is not an input; it is used only to form groups


def psi_table(reference, new, bins=10):
    """The population stability index, with the bins cut at the deciles of the reference data."""
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)[1:-1]))
    edges = np.concatenate([[-np.inf], edges, [np.inf]])
    ref_share = pd.Series(pd.cut(reference, edges)).value_counts(sort=False) / len(reference)
    new_share = pd.Series(pd.cut(new, edges)).value_counts(sort=False) / len(new)
    assert (ref_share > 0).all() and (new_share > 0).all(), "a bin is empty: the PSI would be infinite"
    table = pd.DataFrame({"reference": ref_share, "new": new_share})
    table["new - ref"] = table["new"] - table["reference"]
    table["ln(new / ref)"] = np.log(table["new"] / table["reference"])
    table["contribution"] = table["new - ref"] * table["ln(new / ref)"]
    return table


print("Part 1: PSI of the bill amount, April 2005 (BILL_AMT6) against September 2005 (BILL_AMT1), 30,000 customers")
table = psi_table(df["BILL_AMT6"], df["BILL_AMT1"])
print(table.round(4).to_string())
print(f"PSI = sum of the contributions = {table['contribution'].sum():.4f}")

print("\nFor the case activity: the payment amount, April (PAY_AMT6) against September (PAY_AMT1), 5 bins")
table5 = psi_table(df["PAY_AMT6"], df["PAY_AMT1"], bins=5)
print(table5[["reference", "new"]].round(4).to_string())
print(f"PSI = {table5['contribution'].sum():.4f}")

print("\nPart 2: other distances for the bill amounts of the two months")
ks = ks_2samp(df["BILL_AMT6"], df["BILL_AMT1"])
print(f"mean bill: April {df['BILL_AMT6'].mean():,.0f} NT$, September {df['BILL_AMT1'].mean():,.0f} NT$")
print(f"Kolmogorov-Smirnov statistic {ks.statistic:.4f} (p-value {ks.pvalue:.2e})")
print(f"Wasserstein distance {wasserstein_distance(df['BILL_AMT6'], df['BILL_AMT1']):,.0f} NT$")

print("\nPart 3: the champion's score and one input, training customers against two batches (T24)")
model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
model.fit(X_train, y_train)
score_train = model.predict_proba(X_train)[:, 1]
batches = {"A (all test customers)": X_test, "B (test customers aged 21 to 29)": X_test[X_test["AGE"] <= 29]}
print(f"{'batch':34s} {'customers':>9s} {'PSI of the score':>16s} {'KS of the score':>15s} {'CSI of LIMIT_BAL':>16s}")
for name, batch in batches.items():
    score = model.predict_proba(batch)[:, 1]
    print(f"{name:34s} {len(batch):9d} {psi_table(score_train, score)['contribution'].sum():16.4f} "
          f"{ks_2samp(score_train, score).statistic:15.4f} "
          f"{psi_table(X_train['LIMIT_BAL'], batch['LIMIT_BAL'])['contribution'].sum():16.4f}")

print("\nPart 4: performance by group (test customers): ROC AUC, Gini = 2 x AUC - 1, and KS of the score")
prob = model.predict_proba(X_test)[:, 1]
groups = {"all": np.ones(len(y_test), bool), "male": (sex_test == 1).to_numpy(), "female": (sex_test == 2).to_numpy()}
for low, high in [(21, 29), (30, 39), (40, 49), (50, 59), (60, 79)]:
    groups[f"age {low}-{high}"] = X_test["AGE"].between(low, high).to_numpy()
print(f"{'group':10s} {'customers':>9s} {'defaults':>8s} {'ROC AUC':>7s} {'Gini':>6s} {'KS':>6s}")
for name, g in groups.items():
    yy, pp = y_test.to_numpy()[g], prob[g]
    auc = roc_auc_score(yy, pp)
    ks_score = ks_2samp(pp[yy == 1], pp[yy == 0]).statistic   # defaulters' scores against the others'
    print(f"{name:10s} {g.sum():9d} {yy.sum():8d} {auc:7.3f} {2 * auc - 1:6.3f} {ks_score:6.3f}")
