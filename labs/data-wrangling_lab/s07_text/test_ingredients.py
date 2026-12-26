"""Tests of ingredients.py (Session 7). Run: make test (or python3 test_ingredients.py)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import ingredients as I  # noqa: E402


def same(a, b):
    return len(a) == len(b) and all((x == y) or (pd.isna(x) and pd.isna(y)) for x, y in zip(a, b))


# 7.1
n = I.normalise(pd.Series(["Ingredients: Sugar, Wheat Flour [Maida].", "  MILK   {toned} ", None]))
check(same(n.tolist(), ["sugar, wheat flour (maida)", "milk (toned)", np.nan]), "normalised: %s" % n.tolist())

# 7.2
check_eq(I.split_top("sugar, emulsifiers (322, 471), salt"), ["sugar", "emulsifiers (322, 471)", "salt"],
         "commas inside brackets do not split")
check_eq(I.split_top("a (b (c, d), e); f. g 1.5%, h"), ["a (b (c, d), e)", "f", "g 1.5%", "h"],
         "nested brackets, semicolons, full stops (but not in 1.5)")
check_eq(I.split_top("a), b,, c"), ["a)", "b", "c"], "a stray closing bracket; empty items dropped")
check_eq(I.split_top(None), [], "no list")

# 7.3
check(same(I.percent(pd.Series(["cocoa solids (5.5%)", "sugar", "milk 12 % and 3%"])).tolist(), [5.5, np.nan, 12.0]),
      "the first percentage")

# 7.4
b = I.base_name(pd.Series(["wheat flour (atta) (42%)", "emulsifiers (ins 322 (i), 471)", "and contains salt",
                           "fruit (9%) (papaya, orange", "e-330 & 331"]))
check_eq(b.tolist(), ["wheat flour", "emulsifiers", "salt", "fruit", "e"], "base names: %s" % b.tolist())

# 7.5
c = I.canonical(pd.Series(["iodized salt", "maida", "acidity regulators", "natural flavors", "sugar syrup"]))
check_eq(c.tolist(), ["iodised salt", "refined wheat flour", "acidity regulator", "natural flavour", "sugar syrup"],
         "canonical names")

# 7.6
toy = pd.DataFrame({"code": ["2", "1"], "ingredients_text": ["Water, Sugar (10%), (, Salt", "Maida, Palm Oil"]})
L = I.ingredients_long(toy)
check_eq(list(L.columns), ["code", "rank", "ingredient", "percent"], "the columns")
check_eq(L[["code", "rank", "ingredient"]].values.tolist(),
         [["1", 1, "refined wheat flour"], ["1", 2, "palm oil"], ["2", 1, "water"], ["2", 2, "sugar"]],
         "the long table (the item '(, salt' has an unclosed bracket and an empty name)")
check(same(L["percent"].tolist(), [np.nan, np.nan, np.nan, 10.0]), "percentages")
p = labdata.load_release()
Lp = I.ingredients_long(p)
check_eq(len(Lp), 48013, "rows of the long table of Release 1")
check_eq(Lp["code"].nunique(), 6400, "products with at least one ingredient")
check_eq(Lp["ingredient"].value_counts().head(3).to_dict(), {"sugar": 2409, "iodised salt": 1584,
                                                             "acidity regulator": 1152}, "the commonest ingredients")

# 7.7
pal = I.mentions(p, r"\bpalm")
check_eq(int(pal.sum()), 1631, "lists that mention palm")
check(not pal[p["ingredients_text"].isna()].any(), "no list, no mention")
report("test_ingredients")
