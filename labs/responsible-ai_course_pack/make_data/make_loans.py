#!/usr/bin/env python3
"""Make the made-up loan data of Responsible and Human-centred AI (pack/data/loans.csv).

    python3 make_loans.py OUT.csv

A made-up lender of small business loans in India, 20,000 past applicants. Nothing in it describes real people or
real gaps between real groups: the mechanisms below were planted so that the course can show, with the truth
known, how bias enters a model and what each method can and cannot detect.

The planted world (the "truth"):
  - gender (F, M) and area (rural, urban) are drawn first; a district (D01 to D12) follows the area: D01 to D07
    are mostly rural, D08 to D12 mostly urban, so the district is a proxy for the area.
  - stability, a hidden quality of the applicant's business (standard normal), the same for every group.
  - income (Rs a month): lower in rural areas; years_in_business, existing_loans and past_default as drawn.
  - repaid (1 or 0): drawn from a logistic model of income, years in business, existing loans, past default and
    stability. Gender and area have NO effect on repayment once these are known; rural applicants repay a little
    less often only because their incomes are lower (a difference in base rates).
  - upi_txn, digital payments a month: a record of stability and income that is LOWER for women, because fewer
    women have a phone of their own, and somewhat lower in rural areas, where fewer shops take digital payments
    (measurement bias: the same business shows fewer transactions).
  - approved_hist, the decision of the lender's officers in the past: a noisy judgement of the applicant's true
    chance of repaying, with a penalty for women and for rural applicants (historical bias).
Seeded (seed 504), so the file is the same every time with the same NumPy.
"""
import sys

import numpy as np
import pandas as pd

SEED, N = 504, 20000


def make(n=N, seed=SEED):
    rng = np.random.default_rng(seed)
    gender = np.where(rng.random(n) < 0.46, "F", "M")
    rural = rng.random(n) < 0.58
    area = np.where(rural, "rural", "urban")
    # district: rural applicants mostly in D01-D07, urban mostly in D08-D12
    d_r = rng.integers(1, 8, n)
    d_u = rng.integers(8, 13, n)
    swap = rng.random(n) < 0.12
    dist_num = np.where(rural ^ swap, d_r, d_u)
    district = np.array(["D%02d" % k for k in dist_num])
    age = np.clip(np.round(rng.normal(37, 9, n)), 21, 65).astype(int)
    stability = rng.normal(0, 1, n)
    log_inc = 9.85 + np.where(rural, -0.35, 0.0) + 0.25 * stability + rng.normal(0, 0.45, n)
    income = np.round(np.exp(log_inc), -2)                                   # Rs a month, to the nearest 100
    years = np.clip(np.round(rng.gamma(2.2, 2.6, n)), 0, 35).astype(int)
    existing = rng.poisson(0.7, n)
    past_default = (rng.random(n) < 0.08 + 0.04 * (existing > 1)).astype(int)
    z_inc = (log_inc - 9.65) / 0.5
    logit = 1.55 + 0.75 * z_inc + 0.06 * years - 0.45 * existing - 1.5 * past_default + 0.9 * stability
    p_true = 1 / (1 + np.exp(-logit))
    repaid = (rng.random(n) < p_true).astype(int)
    # digital payments a month: fewer recorded for women at the same stability and income
    log_txn = 2.6 + 0.55 * stability + 0.35 * z_inc + 0.45 * (~rural) - 0.55 * (gender == "F") + rng.normal(0, 0.5, n)
    upi_txn = np.round(np.exp(log_txn)).astype(int)
    # the officers of the past: a noisy view of the true chance, with penalties for women and rural applicants
    officer = logit + rng.normal(0, 0.8, n) - 0.7 * (gender == "F") - 0.5 * rural
    approved_hist = (officer > np.quantile(officer, 0.40)).astype(int)          # 60% approved
    return pd.DataFrame(dict(id=np.arange(1, n + 1), gender=gender, area=area, district=district, age=age,
                             income=income.astype(int), years_in_business=years, existing_loans=existing,
                             past_default=past_default, upi_txn=upi_txn, approved_hist=approved_hist,
                             repaid=repaid))


if __name__ == "__main__":
    df = make()
    df.to_csv(sys.argv[1] if len(sys.argv) > 1 else "loans.csv", index=False)
    print(len(df), "applicants written")
