# T32 demonstration: turn the history of each customer into a list of fixed length (one row of numbers),
# as a recommendation engine needs. Uses our data file. Run with the Lab 3 environment:
#   python t32_customer_vector.py      (in a folder that contains "default of credit card clients.xls")
import pandas as pd

df = pd.read_excel("default of credit card clients.xls", header=1)
bills = ["BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6"]   # September ... April
payments = ["PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6"]
status = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]

vector = pd.DataFrame({
    "ID": df["ID"],
    "age": df["AGE"],                                                  # structural information
    "limit": df["LIMIT_BAL"],
    "mean_bill_3m": df[bills[:3]].mean(axis=1).round(0),               # July to September
    "mean_payment_3m": df[payments[:3]].mean(axis=1).round(0),
    "months_late_6m": (df[status] >= 1).sum(axis=1),                   # months with a repayment delay
    "months_paid_6m": (df[payments] > 0).sum(axis=1),                  # months with a payment above 0
    "bill_change_3m": df["BILL_AMT1"] - df["BILL_AMT4"],               # September bill minus June bill
    "use_of_limit": (df["BILL_AMT1"] / df["LIMIT_BAL"]).round(3),      # September bill / credit limit
})
pd.set_option("display.width", 130)
print(f"customers: {len(vector)}; numbers per customer: {vector.shape[1] - 1}")
print(vector.head(5).to_string(index=False))
print()
print("the same numbers for all customers (summary):")
print(vector.drop(columns="ID").describe().loc[["mean", "50%", "min", "max"]].round(1).to_string())
