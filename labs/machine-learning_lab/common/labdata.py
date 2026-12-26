"""labdata.py: the data set of the lab, for every lab folder.

The data set is the one made in the course Data Wrangling and Visualisation, which runs alongside this one:
Release 1 (one table of products, from its Session 4, Week 2) and Release 2 (ingredients, additives and labels as
long tables, from its Session 8, Week 4). It is clean but not preprocessed: nothing is filled, scaled, encoded or
split. All of that is done here, inside scikit-learn pipelines. Copy the release into release/ with
"make fetch FROM=<your data-wrangling_lab folder>" in l03_handoff, or with FROM= the unpacked reference copy
(machine-learning_reference_release).

    RELEASE                 the folder release/ of this lab pack
    load_release(name)      a table of the data set: "products" (Release 1), or "ingredients", "additives",
                            "labels" (Release 2), as a DataFrame
    NUTRIENTS               the seven nutrients used as features in most labs (grams per 100 g)
    is_test(code)           True for the products of the locked test set: CRC-32 of the barcode, remainder 0 on 5
    split(p)                (train, test): the products of p outside and inside the locked test set (Lab 3)
    complete(p, cols)       the rows of p where every column of cols is given
"""
import os
import zlib

COMMON = os.path.dirname(os.path.abspath(__file__))
RELEASE = os.path.normpath(os.path.join(COMMON, "..", "release"))
FILES = {"products": "products_r1.parquet", "ingredients": "ingredients_r2.parquet",
         "additives": "additives_r2.parquet", "labels": "labels_r2.parquet"}
NUTRIENTS = ["fat", "saturated_fat", "carbohydrates", "sugars", "fibre", "protein", "salt"]


def load_release(name="products"):
    import pandas as pd
    path = os.path.join(RELEASE, FILES[name])
    if not os.path.exists(path):
        which = "Release 1 (Session 4)" if name == "products" else "Release 2 (Session 8)"
        raise SystemExit("labdata: %s not found in %s. It is %s of Data Wrangling and Visualisation: run make fetch in "
                         "l03_handoff, with your own release or the reference copy." % (FILES[name], RELEASE, which))
    return pd.read_parquet(path)


def is_test(code):
    """The locked test set: about one product in five, chosen by the barcode alone, so that it is the same on every
    computer and never depends on the order of the rows."""
    return zlib.crc32(str(code).encode("utf-8")) % 5 == 0


def split(p):
    m = p["code"].map(is_test).astype(bool)
    return p[~m].copy(), p[m].copy()


def complete(p, cols):
    return p[p[list(cols)].notna().all(axis=1)].copy()
