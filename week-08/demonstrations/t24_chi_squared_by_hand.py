"""T24 worked example: the chi-squared test for MARRIAGE, step by step.

Reference data: the 24,000 training customers. New batch: the 1,912 test customers aged 21 to 29 (T10).
MARRIAGE is grouped into 1 (married), 2 (single) and "other" (the codes 0 and 3).
Run it in the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
"""
import pandas as pd
from scipy.stats import chi2, chisquare
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])     # the 22 inputs of Lab 3
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
batch = X_test[X_test["AGE"] <= 29]

names = {1: "married", 2: "single", 0: "other"}
train_counts = X_train["MARRIAGE"].where(X_train["MARRIAGE"].isin([1, 2]), 0).value_counts()
batch_counts = batch["MARRIAGE"].where(batch["MARRIAGE"].isin([1, 2]), 0).value_counts()
print(f"{'group':8s} {'training customers':>18s} {'share':>6s} {'expected in batch':>17s} "
      f"{'observed in batch':>17s} {'(obs - exp)^2 / exp':>19s}")
total = 0.0
observed, expected = [], []
for code in (1, 2, 0):
    share = train_counts[code] / len(X_train)
    exp = share * len(batch)
    obs = batch_counts.get(code, 0)
    part = (obs - exp) ** 2 / exp
    total += part
    observed.append(obs)
    expected.append(exp)
    print(f"{names[code]:8s} {train_counts[code]:>18,} {share:>6.3f} {exp:>17,.1f} {obs:>17,} {part:>19.1f}")
print(f"chi-squared statistic (the sum): {total:.1f}")
print(f"p-value from the chi-squared distribution with 2 degrees of freedom: {chi2.sf(total, df=2):.1e}")
print(f"the same with scipy.stats.chisquare: statistic {chisquare(observed, expected).statistic:.1f}")
