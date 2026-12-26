"""show_review1.py (Session 12): the answers of the review tasks on Release 1 and Release 2."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import review1 as r  # noqa: E402

pd.set_option("display.width", 110)
p = labdata.load_release()
labels, adds = labdata.load_release("labels"), labdata.load_release("additives")
print("1. Haldiram's, written HALDIRAM'S:")
print(r.brand_report(p, "HALDIRAM'S").to_string())
print("\n2. median sugars with and without the label 'no added sugar' (subgroups with 5 of each):")
print(r.label_effect(p, labels, "no-added-sugar", "sugars").round(2).to_string())
print("\n3. share of products listing a colour, by food group:")
print(r.additive_class_share(p, adds, "colour").round(3).to_string())
table, tidy = r.nova_medians(p, "salt")
print("\n4. median salt by food group and NOVA group: %d x %d table, %d tidy rows; the first rows:"
      % (table.shape + (len(tidy),)))
print(tidy.head(4).to_string(index=False))
