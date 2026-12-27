"""labdata.py: where the files of the lab are, for every session folder.

    DATA                  the folder data/ of the course (the raw export, the taxonomies, the provenance)
    RELEASE               the folder release/ of the course, where Sessions 4 and 8 write the prepared data set
    raw_path(name)        the path of a file of data/
    load_release(name)    a table of the prepared data set: "products" (Release 1, Session 4), or "ingredients",
                          "additives", "labels" (Release 2, Session 8), read from release/ as a DataFrame
"""
import os

COMMON = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(COMMON, "..", "data"))
RELEASE = os.path.normpath(os.path.join(COMMON, "..", "release"))
FILES = {"products": "products_r1.parquet", "rejects": "rejects_r1.csv", "ingredients": "ingredients_r2.parquet",
         "additives": "additives_r2.parquet", "labels": "labels_r2.parquet"}


def raw_path(name):
    return os.path.join(DATA, name)


def load_release(name="products"):
    import pandas as pd
    path = os.path.join(RELEASE, FILES[name])
    if not os.path.exists(path):
        which = "Session 4 (make release in s04_release)" if name in ("products", "rejects") else \
            "Session 8 (make release in s08_tags)"
        raise SystemExit("labdata: %s not found. Make it in %s, or ask the teacher for the reference copy and "
                         "put it in %s." % (FILES[name], which, RELEASE))
    if path.endswith(".csv"):
        return pd.read_csv(path, dtype={"code": str})
    return pd.read_parquet(path)
