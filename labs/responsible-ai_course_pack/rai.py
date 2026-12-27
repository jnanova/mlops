"""rai.py: the data of the Responsible and Human-centred AI course library, and two small helpers.

    import rai
    loans = rai.load_loans()        # the made-up lender's 20,000 past applicants (data/loans.csv)
    food = rai.load_food()          # packaged foods sold in India with all seven nutrients and a NOVA group
    register = rai.load_register()  # a made-up town's adults, with names (data/register.csv)
    clinic = rai.load_clinic()      # the made-up clinic's records, names removed (data/clinic.csv)

Nothing here hides a method of the course: the fairness measures, explanations, privacy mechanisms and checks of
robustness are written out in the notes, in a few lines of NumPy, pandas or scikit-learn each.
"""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

NUTRIENTS = ["fat", "saturated_fat", "carbohydrates", "sugars", "fibre", "protein", "salt"]


def load_loans():
    """The made-up loan data: one row per past applicant (see data/README.md for every column)."""
    return pd.read_csv(os.path.join(DATA, "loans.csv"))


def loan_features(d, with_gender=False):
    """The features of the lender's model: log income, years in business, existing loans, a past default, log of
    digital payments a month, and the district (one column per district). The gender column only if asked."""
    X = pd.DataFrame({"log_income": np.log(d["income"]), "years": d["years_in_business"],
                      "existing": d["existing_loans"], "past_default": d["past_default"],
                      "log_upi": np.log1p(d["upi_txn"])}, index=d.index)
    X = X.join(pd.get_dummies(d["district"], dtype=float))
    if with_gender:
        X["female"] = (d["gender"] == "F").astype(float)
    return X


def loan_split(d):
    """The fixed split of the course: applicants whose id ends in 0, 1 or 2 are the test set (30%)."""
    test = (d["id"] % 10) < 3
    return d[~test], d[test]


def load_food():
    """Products with all seven nutrients (g per 100 g) and a NOVA group; upf = 1 for NOVA 4 (ultra-processed)."""
    d = pd.read_csv(os.path.join(DATA, "food.csv.gz"), dtype={"code": str})
    d = d.dropna(subset=NUTRIENTS + ["nova_group"]).reset_index(drop=True)
    d["upf"] = (d["nova_group"] == 4).astype(int)
    return d


def load_register():
    """The made-up register of a town's 24,509 adults: person_id, name, PIN code, sex, date of birth."""
    return pd.read_csv(os.path.join(DATA, "register.csv"), dtype={"pin": str})


def load_clinic():
    """The made-up clinic's 3,000 records of 2025, names removed: record, person_id (kept only so that attacks can
    be checked), PIN code, sex, date of birth, visit date and diagnosis."""
    return pd.read_csv(os.path.join(DATA, "clinic.csv"), dtype={"pin": str})
