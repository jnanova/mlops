#!/usr/bin/env python3
"""check_release.py: checks a release of the data set against its contract and against the reference copy.

    python3 check_release.py [FOLDER]        FOLDER: where the release is (default: release/ of the course)

Release 1 (made in Session 4 of the course Data Wrangling and Visualisation) is checked always; Release 2
(Session 8 of that course) when its files are there. The contract:
codes unique and present in every table, the columns and types of the data dictionary, the four core values
present, no rule of quality broken. Then every column is compared with the reference copy through a fingerprint
(release_reference.json, beside this script): numbers rounded to 6 decimals, written as text, and hashed.
It ends with "RELEASE 1 OK" (and "RELEASE 2 OK") or with the problems found, and exits with 1 if there are any.
"""
import hashlib
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCE = os.path.join(HERE, "release_reference.json")
TABLES = {1: ["products_r1.parquet"], 2: ["ingredients_r2.parquet", "additives_r2.parquet", "labels_r2.parquet"]}
CORE = ["energy_kcal", "fat", "carbohydrates", "protein"]
PARTS = [("sugars", "carbohydrates"), ("added_sugars", "sugars"), ("saturated_fat", "fat"), ("trans_fat", "fat")]
NUTRIENTS = ["fat", "saturated_fat", "trans_fat", "carbohydrates", "sugars", "added_sugars", "fibre", "protein",
             "salt"]


def column_text(s):
    """The values of a column as lines of text, the same on every computer."""
    if pd.api.types.is_float_dtype(s):
        return s.map(lambda v: "" if pd.isna(v) else "%.6f" % v)
    if pd.api.types.is_datetime64_any_dtype(s):
        return s.dt.strftime("%Y-%m-%dT%H:%M:%S").fillna("")
    return s.astype(object).map(lambda v: "" if pd.isna(v) else str(v))


def fingerprint(df):
    return {"rows": len(df), "columns": {c: str(df[c].dtype) for c in df.columns},
            "hashes": {c: hashlib.sha256("\n".join(column_text(df[c])).encode("utf-8")).hexdigest()[:16]
                       for c in df.columns}}


def contract(name, df, products_codes):
    """Problems with the contract of one table, as a list of sentences."""
    bad = []
    if "code" not in df.columns or df["code"].isna().any():
        return ["%s: every row needs a code" % name]
    if name == "products_r1.parquet":
        if df["code"].duplicated().any():
            bad.append("%s: %d codes appear twice" % (name, df["code"].duplicated().sum()))
        miss = df[CORE].isna().any(axis=1).sum()
        if miss:
            bad.append("%s: %d products lack a core value" % (name, miss))
        v = df[NUTRIENTS]
        if ((v < 0) | (v > 100)).any(axis=None):
            bad.append("%s: a nutrient outside 0 to 100 g" % name)
        for part, whole in PARTS:
            n = (df[part] > df[whole] + 0.5).sum()
            if n:
                bad.append("%s: %d products with %s > %s" % (name, n, part, whole))
    else:
        out = ~df["code"].isin(products_codes)
        if out.any():
            bad.append("%s: %d rows whose code is not in Release 1" % (name, out.sum()))
    return bad


def check(folder):
    ref = json.load(open(REFERENCE, encoding="utf-8"))
    problems, codes, done = [], None, []
    for release, files in TABLES.items():
        if release == 2 and not os.path.exists(os.path.join(folder, files[0])):
            break
        before = len(problems)
        for f in files:
            path = os.path.join(folder, f)
            if not os.path.exists(path):
                problems.append("%s is missing" % f)
                continue
            df = pd.read_parquet(path)
            if release == 1:
                codes = set(df["code"])
            print("%-24s %6d rows, %2d columns" % (f, len(df), df.shape[1]))
            problems += contract(f, df, codes)
            fp, want = fingerprint(df), ref[f]
            if fp["rows"] != want["rows"]:
                problems.append("%s: %d rows, the reference copy has %d" % (f, fp["rows"], want["rows"]))
            if list(fp["columns"]) != list(want["columns"]):
                problems.append("%s: the columns differ from the data dictionary: %s" % (f, ", ".join(
                    sorted(set(fp["columns"]) ^ set(want["columns"]))) or "same names, another order"))
            for c, t in want["columns"].items():
                if c in fp["columns"] and fp["columns"][c] != t:
                    problems.append("%s: column %s has type %s, the reference copy %s" % (f, c, fp["columns"][c], t))
            differ = [c for c, h in want["hashes"].items() if c in fp["hashes"] and fp["hashes"][c] != h]
            if differ and fp["rows"] == want["rows"]:
                problems.append("%s: these columns differ from the reference copy: %s" % (f, ", ".join(differ)))
        if len(problems) == before:
            done.append(release)
    for p in problems:
        print("  PROBLEM:", p)
    for r in done:
        print("RELEASE %d OK: the same as the reference copy" % r)
    if problems:
        print("Make the release again in your data-wrangling_lab folder (make release in s04_release and s08_tags), "
              "or use the reference copy (machine-learning_reference_release) until then.")
    return 1 if problems else 0


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "release")
    sys.exit(check(folder))
