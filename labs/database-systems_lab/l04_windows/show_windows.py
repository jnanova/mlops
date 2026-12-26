"""show_windows.py (Lab 4): the taxonomy of categories through the view l04.category_closure: how deep it is, the
chain of ancestors of one category, and a chart of the products added each year with the running share."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402

conn = labdb.connect()
if labdb.todos("views.sql"):
    sys.exit("show_windows: views.sql is not finished yet (steps %s)" % ", ".join(labdb.todos("views.sql")))
labdb.script(conn, "views.sql")
n, pairs, deepest = labdb.rows(conn, "SELECT count(DISTINCT tag), count(*), max(depth) FROM l04.category_closure")[0]
print("taxonomy: %d categories, %d (category, ancestor) pairs, the longest shortest chain has %d steps"
      % (n, pairs, deepest))
print("categories by the depth of their farthest ancestor:")
for d, k in labdb.rows(conn, "SELECT depth, count(*) FROM (SELECT tag, max(depth) AS depth FROM l04.category_closure "
                             "GROUP BY tag) t GROUP BY depth ORDER BY depth"):
    print("  depth %d: %4d %s" % (d, k, "#" * max(1, k // 20)))
tag = "en:chocolate-sandwich-cookies"
print()
print("the ancestors of %s:" % tag)
for a, d in labdb.rows(conn, "SELECT ancestor, depth FROM l04.category_closure WHERE tag = %s AND depth > 0 "
                             "ORDER BY depth, ancestor", (tag,)):
    print("  %d  %s" % (d, a))
if not labdb.todos("w3_years.sql"):
    rows, _ = labdb.query_file(conn, "w3_years.sql")
    import matplotlib.pyplot as plt
    labplot.setup()
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar([r[0] for r in rows], [r[1] for r in rows], color=labplot.PALETTE[0], label="added that year")
    ax.set_xlabel("year the product was added to Open Food Facts")
    ax.set_ylabel("products added")
    ax2 = ax.twinx()
    ax2.plot([r[0] for r in rows], [float(r[4]) for r in rows], color=labplot.PALETTE[3], marker="o", ms=3,
             label="share of all, so far")
    ax2.set_ylim(0, 1.05)
    ax2.set_ylabel("running share")
    ax2.grid(False)
    ax.set_title("Products of the release by the year they were added (window functions)")
    print()
    print("saved", labplot.save(fig, "lab04_years"))
