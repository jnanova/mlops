"""Tests of tags.py (Session 8). Run: make test (or python3 test_tags.py)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
from labtest import check, check_eq, report  # noqa: E402
import tags as T  # noqa: E402

p = labdata.load_release()
add_tax = json.load(open(labdata.raw_path("additives.json"), encoding="utf-8"))
cats = json.load(open(labdata.raw_path("categories.json"), encoding="utf-8"))
toy = pd.DataFrame({"code": ["9", "8", "7"], "additives_tags": ["en:e330, en:e322", None, "en:e0000,,en:e330"],
                    "labels_tags": ["en:vegetarian,fr:bio", "en:vegan", None]})

# 8.1
e = T.explode_tags(toy, "additives_tags")
check_eq(e.values.tolist(), [["9", "en:e330"], ["9", "en:e322"], ["7", "en:e0000"], ["7", "en:e330"]],
         "one row per tag, spaces and empty tags removed")
check_eq(list(e.index), [0, 1, 2, 3], "a new index")
check_eq(len(T.explode_tags(p, "additives_tags")), 17002, "additive tags of Release 1")

# 8.2
t = T.additive_table(add_tax)
check_eq(list(t.columns), ["tag", "e_number", "name", "additive_class", "vegetarian"], "the columns")
check_eq(len(t), 764, "entries of the taxonomy")
row = t.set_index("tag").loc["en:e471"]
check_eq(row.tolist(), ["E471", "Mono- and diglycerides of fatty acids", "emulsifier", "maybe"], "E471")
check_eq(t.set_index("tag").loc["en:e150d", "e_number"], "E150d", "the letter of an E number kept as it is")

# 8.3
L, unknown = T.additives_long(toy, add_tax)
check_eq(list(L.columns), ["code", "tag", "e_number", "name", "additive_class"], "the columns of the long table")
check_eq(L["name"].tolist()[:2], ["Citric acid", "Lecithins"], "names joined")
check(pd.isna(L.loc[2, "name"]), "an unknown tag keeps its row")
check_eq(unknown.to_dict(), {"en:e0000": 1}, "the unknown tags")
Lp, up = T.additives_long(p, add_tax)
check_eq(len(Lp), 17002, "every tag keeps its row")
check_eq(up.to_dict(), {"en:e386": 1}, "one unknown tag in Release 1")
check_eq(Lp["additive_class"].value_counts().head(2).to_dict(), {"emulsifier": 4414, "antioxidant": 3507},
         "the commonest classes")

# 8.4
lb = T.labels_long(toy)
check_eq(lb.values.tolist(), [["9", "vegetarian"], ["8", "vegan"]], "English labels only")
check_eq(T.labels_long(p)["label"].value_counts().head(2).to_dict(), {"vegetarian": 3419, "green-dot-india": 3235},
         "the commonest labels")

# 8.5
check_eq(T.ancestors("en:biscuits", cats), {"en:biscuits-and-cakes", "en:biscuits-and-crackers", "en:snacks",
                                            "en:sweet-snacks"}, "the ancestors of biscuits")
check_eq(T.ancestors("en:no-such-tag", cats), set(), "a tag not in the taxonomy")
small = {"a": {"parents": ["b", "c"]}, "b": {"parents": ["d"]}, "c": {"parents": ["d"]}, "d": {}}
check_eq(T.ancestors("a", small), {"b", "c", "d"}, "two paths to the same ancestor")

# 8.6
toyc = pd.DataFrame({"code": ["1", "2", "3"], "categories_tags": ["a", "c,x", None]})
check_eq(T.under(toyc, small, "c").tolist(), [True, True, False], "under c: a (through its parent) and c")
check_eq(int(T.under(p, cats, "en:biscuits").sum()), 592, "products under biscuits")
check_eq(int(T.under(p, cats, "en:instant-noodles").sum()), 144, "products under instant noodles")
report("test_tags")
