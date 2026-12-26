"""show_tags.py (Session 8): tags, taxonomies and the tables of Release 2. Saves out/top_additives.png."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import labplot  # noqa: E402
import tags as T  # noqa: E402

p = labdata.load_release()
add_tax = json.load(open(labdata.raw_path("additives.json"), encoding="utf-8"))
cats = json.load(open(labdata.raw_path("categories.json"), encoding="utf-8"))
print("one entry of additives.json:")
print(json.dumps(add_tax["en:e471"], ensure_ascii=False, indent=1))
L, unknown = T.additives_long(p, add_tax)
print("\nadditives: %d rows for %d products; tags not in the taxonomy: %s" %
      (len(L), L["code"].nunique(), unknown.to_dict()))
print(L.head(4).to_string(index=False))
lb = T.labels_long(p)
print("\nlabels: %d rows; the commonest:" % len(lb))
print(lb["label"].value_counts().head(6).to_string())
print("\nancestors of en:instant-noodles:", sorted(T.ancestors("en:instant-noodles", cats)))
for top in ("en:snacks", "en:biscuits", "en:instant-noodles", "en:beverages", "en:dairies"):
    print("  products under %-20s %5d" % (top, T.under(p, cats, top).sum()))

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
top = L.groupby(["e_number", "name", "additive_class"]).size().sort_values().tail(15)
labels = ["%s %s" % (e, n if len(n) < 34 else n[:32] + "...") for e, n, _ in top.index]
classes = [c for _, _, c in top.index]
cmap = {c: labplot.PALETTE[i % 8] for i, c in enumerate(dict.fromkeys(reversed(classes)))}
fig, ax = plt.subplots(figsize=(7.2, 5.2))
ax.barh(labels, top.to_numpy(), color=[cmap[c] for c in classes])
handles = [Patch(color=col, label=c) for c, col in cmap.items()]    # an empty bar would not carry its colour
ax.legend(handles=handles, title="first class", fontsize=8, title_fontsize=8, loc="lower right")
ax.set_xlabel("products of Release 1 that list the additive")
ax.set_title("The 15 commonest additives, named from the taxonomy")
ax.grid(axis="y", visible=False)
print("\nsaved", labplot.save(fig, "top_additives"))
