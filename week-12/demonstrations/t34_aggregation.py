# T34 demonstration: a forecast for a group is easier than a forecast for one customer (the law of large numbers),
# and forecasts at two levels must add up. The champion's probabilities of default play the role of a forecast:
# the sum of the probabilities of a group of customers is the forecast of the number of defaults in that group.
# Run with the Lab 3 environment, in a folder that contains "default of credit card clients.xls".
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})
X = df.drop(columns=["ID", "SEX", "default"])          # the champion's 22 inputs
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
model = HistGradientBoostingClassifier(learning_rate=0.1, max_iter=100, max_leaf_nodes=7, random_state=42)
p = model.fit(X_train, y_train).predict_proba(X_test)[:, 1]   # one forecast for each of the 6,000 test customers
actual = y_test.to_numpy()                                     # what really happened (1 = default)

print("Part 1: the same 6,000 test customers, cut at random into groups of equal size")
print("Forecast of a group = sum of the probabilities of its customers; error = forecast - actual number of defaults.")
order = np.random.default_rng(42).permutation(len(actual))     # one random order of the test customers
print()
print("The 6 groups of 1,000 customers:")
print("group  forecast  actual   error  error as a share of the group")
for i, g in enumerate(np.array_split(order, 6), start=1):
    forecast, real = p[g].sum(), actual[g].sum()
    print(f"  {i}      {forecast:7.2f}    {real:4d}  {forecast - real:+6.2f}   {(forecast - real) / len(g):+.5f}")
print()
too_high = np.minimum(1.2 * p, 1.0)                            # a biased forecast: every probability 20% too high
print("Typical error of the share of defaults in a group (the root of the mean squared error over the groups):")
print("group size  groups  champion  expected if the probabilities are right  probabilities x 1.2")
for size in [1, 10, 100, 1000, 6000]:
    groups = np.array_split(order, len(actual) // size)
    errors = np.array([p[g].mean() - actual[g].mean() for g in groups])      # error of the share of defaults
    errors_high = np.array([too_high[g].mean() - actual[g].mean() for g in groups])
    typical, typical_high = np.sqrt(np.mean(errors ** 2)), np.sqrt(np.mean(errors_high ** 2))
    expected = np.sqrt(np.mean(p * (1 - p)) / size)
    print(f"{size:10d}  {len(groups):6d}  {typical:8.4f}  {expected:39.4f}  {typical_high:19.4f}")

print()
print("Part 2: forecasts at two levels (all customers, and the four education groups) that must add up")
names = {1: "graduate school", 2: "university", 3: "high school"}
group_train = X_train["EDUCATION"].map(names).fillna("other")
group_test = X_test["EDUCATION"].map(names).fillna("other")
labels = ["graduate school", "university", "high school", "other"]
print("Method A: each level has its own forecast, the share of defaults of the training customers of that level")
print("Method B: every level is the sum of the customers' probabilities (bottom-up)")
print()
print("  level         customers  method A  method B  actual")
sum_a = sum_b = 0.0
for label in labels:
    in_test = (group_test == label).to_numpy()
    a = y_train[group_train == label].mean() * in_test.sum()
    b = p[in_test].sum()
    sum_a, sum_b = sum_a + a, sum_b + b
    print(f"  {label:15s}   {in_test.sum():5d}   {a:7.2f}   {b:7.2f}   {actual[in_test].sum():5d}")
print(f"  sum of the 4 groups       {sum_a:7.2f}   {sum_b:7.2f}   {actual.sum():5d}")
total_a = y_train.mean() * len(actual)
print(f"  all customers     {len(actual):5d}   {total_a:7.2f}   {p.sum():7.2f}   {actual.sum():5d}")
print(f"Method A: the groups add up to {sum_a:.2f}, but its forecast for all customers is {total_a:.2f} "
      f"(difference {sum_a - total_a:+.2f}).")
print(f"Method B: the groups add up to {sum_b:.2f}, the same as its forecast for all customers ({p.sum():.2f}).")
print()
print("Method A made to add up: each group's forecast multiplied by "
      f"{total_a:.2f} / {sum_a:.2f} = {total_a / sum_a:.4f}")
for label in labels:
    in_test = (group_test == label).to_numpy()
    a = y_train[group_train == label].mean() * in_test.sum()
    print(f"  {label:15s}   {a:7.2f} -> {a * total_a / sum_a:7.2f}")
