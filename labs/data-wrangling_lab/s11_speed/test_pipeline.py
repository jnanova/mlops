"""Tests of pipeline.py (Session 11). Run: make test (or python3 test_pipeline.py)."""
import inspect
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import pipeline as P  # noqa: E402

p = labdata.load_release()

# 11.1
a, b = P.messy_summary(p), P.chained_summary(p)
check_eq(list(b.columns), ["n", "energy", "fat_share"], "the columns")
check(a.equals(b), "the chain gives the same table as the messy version")
src = inspect.getsource(P.chained_summary)
body = src.split('"""', 2)[2]
check(" = " not in body, "nothing is assigned in the chain")
check_eq(b.index[0], "Nuts", "the subgroup with most energy from fat")

# 11.2 and 11.3
toy = pd.DataFrame({"fat": [1.0, 0.0], "carbohydrates": [0.0, 2.0], "protein": [3.0, 0.0]}, index=[7, 9])
check_eq(P.atwater_loop(toy), [21.0, 8.0], "the loop on a small table")
v = P.atwater_vector(toy)
check_eq(v.tolist(), [21.0, 8.0], "whole columns on a small table")
check_eq(list(v.index), [7, 9], "the index kept")
check(np.allclose(P.atwater_loop(p), P.atwater_vector(p)), "loop and columns agree on Release 1")
check(np.allclose(P.atwater_apply(p), P.atwater_vector(p)), "apply and columns agree")
check("for " not in inspect.getsource(P.atwater_vector).split('"""', 2)[2], "no loop in atwater_vector")

# 11.4
mt = P.memory_table(p)
check_eq(list(mt.columns), ["distinct", "as_text", "as_category"], "the columns")
check_eq(mt.loc["food_group", "distinct"], 11, "eleven food groups")
check(mt.loc["food_group", "as_category"] * 10 < mt.loc["food_group", "as_text"],
      "a category of 11 values takes less than a tenth of the memory of the text")

# 11.5
path = labdata.raw_path("world_sample_raw.tsv.gz")
c = P.count_in_chunks(path, "pnns_groups_1", 3000)
full = pd.read_csv(path, sep="\t", usecols=["pnns_groups_1"])["pnns_groups_1"].value_counts()
check_eq(c.to_dict(), full.to_dict(), "counts in chunks = counts of the whole file")
check_eq(str(c.dtype), "int64", "whole numbers")
check_eq(c.index[0], "Sugary snacks", "the largest group of the world sample")
report("test_pipeline")
