# T7 demonstration: two small pieces of exploratory data analysis (EDA) on our data.
import pandas as pd

df = pd.read_excel("default of credit card clients.xls", header=1)
df = df.rename(columns={"default payment next month": "default"})

print("1. Default rate by repayment status in September 2005 (PAY_0)")
table = df.groupby("PAY_0")["default"].agg(customers="count", default_rate="mean")
print(table.round(3).to_string())

print("\n2. How well is each age group represented?")
age_groups = pd.cut(df["AGE"], bins=[20, 29, 39, 49, 59, 79],
                    labels=["21-29", "30-39", "40-49", "50-59", "60-79"])
counts = age_groups.value_counts(sort=False)
share = (counts / len(df) * 100).round(1)
print(pd.DataFrame({"customers": counts, "percent_of_all": share}).to_string())
