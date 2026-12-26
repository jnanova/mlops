#!/usr/bin/env python3
"""Make the made-up clinic data of Responsible and Human-centred AI (pack/data/register.csv and pack/data/clinic.csv).

    python3 make_clinic.py OUTDIR

A made-up town of about 24,000 adults in eight postal areas, and the records of 3,000 of them who visited the town's
clinic in 2025. Nothing in it describes real people: the names are common Indian given names and surnames put
together at random, and the postal codes 999011 to 999024 are not civilian PIN codes.

  register.csv  a list of the town's adults with name, PIN code, sex and date of birth: the kind of list that an
                attacker can hold (a membership register, a customer list, a leaked database).
  clinic.csv    the clinic's records "de-identified" by removing names: PIN code, sex, date of birth, visit date
                and diagnosis. Each record belongs to one person in the register (the column person_id, kept so
                that the course can check its attacks; a real release would not have it).

Seeded (seed 5042), so the files are the same every time with the same NumPy.
"""
import os
import sys

import numpy as np
import pandas as pd

SEED = 5042
PINS = ["999011", "999012", "999013", "999014", "999021", "999022", "999023", "999024"]
F_NAMES = ("Aarti Aishwarya Anita Anjali Anusha Bhavana Deepa Divya Gayatri Geeta Hema Indira Jaya Jyoti Kavita "
           "Kavya Lakshmi Lalitha Madhavi Meena Meera Nandini Neha Nirmala Padma Pooja Priya Radha Rani Rekha "
           "Revathi Rupa Sangeeta Sarala Saraswati Savitri Shanti Sharada Shobha Shruti Sita Sneha Sudha Sujatha "
           "Sunita Swapna Uma Usha Vani Vasanthi Vidya Vijaya").split()
M_NAMES = ("Abhishek Ajay Amit Anand Anil Arjun Arun Ashok Balaji Bharat Chandra Deepak Dinesh Ganesh Gopal Hari "
           "Harish Jagdish Kiran Krishna Kumar Mahesh Manoj Mohan Murali Naresh Naveen Prakash Pramod Rahul Raja "
           "Rajesh Rakesh Ramesh Ravi Sanjay Satish Shankar Shiva Srinivas Suresh Sunil Ramana Venkat Vijay "
           "Vinod Vishnu Yogesh").split()
SURNAMES = ("Acharya Bhat Chari Das Desai Gowda Hegde Iyer Joshi Kamath Kulkarni Kumar Menon Mishra Murthy Naidu "
            "Nair Patil Pillai Prasad Rao Reddy Sastry Setty Sharma Shetty Singh Varma Yadav").split()
DIAG = ["fever", "injury", "diabetes", "hypertension", "asthma", "tuberculosis", "depression", "HIV", "pregnancy care"]


def make(outdir):
    rng = np.random.default_rng(SEED)
    sizes = rng.integers(2000, 4200, len(PINS))
    rows = []
    ref = pd.Timestamp("2026-01-01")
    ages = np.arange(18, 91)
    w = np.exp(-(ages - 18) / 30.0)
    w /= w.sum()
    pid = 0
    for pin, n in zip(PINS, sizes):
        sex = rng.choice(["F", "M"], n)
        age = rng.choice(ages, n, p=w)
        days = rng.integers(0, 365, n)
        for s, a, dd in zip(sex, age, days):
            pid += 1
            dob = ref - pd.DateOffset(years=int(a)) - pd.Timedelta(days=int(dd))
            first = rng.choice(F_NAMES if s == "F" else M_NAMES)
            rows.append((pid, first + " " + rng.choice(SURNAMES), pin, s, dob.date().isoformat(), int(a)))
    reg = pd.DataFrame(rows, columns=["person_id", "name", "pin", "sex", "dob", "age"])
    # 3,000 clinic visitors, older people more likely to visit
    p = (1 + reg.age.to_numpy() / 25.0)
    p /= p.sum()
    idx = rng.choice(len(reg), 3000, replace=False, p=p)
    vis = reg.iloc[np.sort(idx)].copy()
    diag = []
    for a, s in zip(vis.age, vis.sex):
        wt = np.array([20, 10, 2 + 0.25 * max(a - 30, 0), 1 + 0.35 * max(a - 30, 0), 5, 2.5, 5, 0.8,
                       14 if (s == "F" and a <= 42) else 0], float)
        diag.append(rng.choice(DIAG, p=wt / wt.sum()))
    vis["diagnosis"] = diag
    vis["visit_date"] = [(pd.Timestamp("2025-01-01") + pd.Timedelta(days=int(d))).date().isoformat()
                         for d in rng.integers(0, 365, len(vis))]
    clinic = vis[["person_id", "pin", "sex", "dob", "visit_date", "diagnosis"]].sample(frac=1, random_state=SEED)
    clinic.insert(0, "record", np.arange(1, len(clinic) + 1))
    reg[["person_id", "name", "pin", "sex", "dob"]].to_csv(os.path.join(outdir, "register.csv"), index=False)
    clinic.to_csv(os.path.join(outdir, "clinic.csv"), index=False)
    return reg, clinic


if __name__ == "__main__":
    r, c = make(sys.argv[1] if len(sys.argv) > 1 else ".")
    print(len(r), "adults in the register;", len(c), "clinic records")
    print(c.diagnosis.value_counts().to_dict())
