"""Check the credit card default data and print a short report.

Run this script from the project folder:
    python src/check_data.py
"""
from pathlib import Path

import pandas as pd

DATA_FILE = Path("data/raw/default of credit card clients.xls")
TARGET = "default payment next month"

# Show wide tables on one line where possible.
pd.set_option("display.width", 120)

# Step 1. Read the file.
# Row 1 of the sheet holds short codes (X1, X2, ..., Y).
# Row 2 holds the real column names, so we tell pandas to use it: header=1.
df = pd.read_excel(DATA_FILE, header=1)

print("1. Size of the table")
print(f"   Rows: {df.shape[0]}, columns: {df.shape[1]}")

print("\n2. Column names")
print("  ", list(df.columns))

print("\n3. Missing values (total over all columns)")
print("  ", int(df.isna().sum().sum()))

print("\n4. Target column: number and share of each class")
counts = df[TARGET].value_counts().sort_index()
for value, count in counts.items():
    print(f"   {value}: {count} customers ({count / len(df):.2%})")

print("\n5. Codes found in the category columns")
documented = {
    "SEX": {1, 2},
    "EDUCATION": {1, 2, 3, 4},
    "MARRIAGE": {1, 2, 3},
}
for column, allowed in documented.items():
    found = {int(k): int(v) for k, v in df[column].value_counts().sort_index().items()}
    not_described = sorted(set(found) - allowed)
    print(f"   {column}: {found}")
    print(f"      Codes not in the official description: {not_described}")

print("\n6. Codes found in the repayment status columns")
documented_pay = {-1, 1, 2, 3, 4, 5, 6, 7, 8, 9}
for column in ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]:
    found = sorted(int(v) for v in df[column].unique())
    not_described = sorted(set(found) - documented_pay)
    print(f"   {column}: {found}   not described: {not_described}")

print("\n7. Summary of four numeric columns")
print(df[["LIMIT_BAL", "AGE", "BILL_AMT1", "PAY_AMT1"]].describe().round(1))

print("\n8. Other checks")
print(f"   Repeated ID values: {df['ID'].duplicated().sum()}")
print(f"   Rows that repeat another row exactly (ignoring ID): "
      f"{df.drop(columns='ID').duplicated().sum()}")
bill_columns = [f"BILL_AMT{i}" for i in range(1, 7)]
print(f"   Customers with at least one negative bill amount: "
      f"{(df[bill_columns] < 0).any(axis=1).sum()}")

print("\n9. Default rate by age group")
age_groups = pd.cut(df["AGE"], bins=[20, 29, 39, 49, 59, 79],
                    labels=["21-29", "30-39", "40-49", "50-59", "60-79"])
summary = df.groupby(age_groups, observed=True)[TARGET].agg(["count", "mean"])
for group, row in summary.iterrows():
    print(f"   {group}: {int(row['count'])} customers, default rate {row['mean']:.2%}")
