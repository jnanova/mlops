"""show_interactive.py (Session 21): three interactive charts, saved as pages in out/ that work offline."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdata  # noqa: E402
import interactive as I  # noqa: E402

p = labdata.load_release()
fig = I.tidy_look(I.scatter_px(p), "Fat against carbohydrates: hover to see each product")
print("scatter: %d traces (%s), %d points" % (len(fig.data), fig.data[0].type, sum(len(t.x) for t in fig.data)))
print("the hover of a point:", fig.data[0].hovertemplate.replace("<br>", " | "))
for name, f in (("scatter", fig),
                ("sugars_hist", I.tidy_look(I.hist_px(p, "sugars", ["Beverages", "Milk and dairy products",
                                                                    "Sugary snacks"]), "Sugars in three groups")),
                ("salt_box", I.tidy_look(I.box_px(p, "salt", "Salty snacks"), "Salt in salty snacks"))):
    path = I.save_html(f, "out/%s.html" % name)
    print("saved %-22s %5.1f MB" % (path, os.path.getsize(path) / 1e6))
print("the figure as a dict: keys", sorted(fig.to_dict()), "| layout keys:", len(fig.to_dict()["layout"]))
