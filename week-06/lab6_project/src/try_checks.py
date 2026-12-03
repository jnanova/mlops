"""Try check_customer on the example customer, and on copies of it with one mistake each.

Usage (from the project folder):  python src/try_checks.py
"""
import json

from checks import check_customer

with open("input_schema.json") as f:
    schema = json.load(f)
with open("examples/customer.json") as f:
    example = json.load(f)

# Each case: a description, and the changes to make in a copy of the example customer.
cases = [
    ("the example customer", {}),
    ("AGE as text", {"AGE": "thirty-five"}),
    ("LIMIT_BAL negative", {"LIMIT_BAL": -50000}),
    ("AGE 76", {"AGE": 76}),
    ("AGE 35.0", {"AGE": 35.0}),
    ("AGE True", {"AGE": True}),
    ("two mistakes", {"EDUCATION": 7, "PAY_0": "late"}),
]
for description, changes in cases:
    customer = dict(example)
    customer.update(changes)
    print(f"{description:22s} {check_customer(customer, schema)}")

# One more case: the input AGE is missing.
customer = dict(example)
del customer["AGE"]
print(f"{'AGE missing':22s} {check_customer(customer, schema)}")
