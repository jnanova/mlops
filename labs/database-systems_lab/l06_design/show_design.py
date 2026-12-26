"""show_design.py (Lab 6): from the wide table to its design. Finds the FDs that hold in the data, takes the ones
that are rules, decomposes the wide table, and shows what the decomposition saves and what NULLs do to it."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import labplot  # noqa: E402
import fd  # noqa: E402

conn = labdb.connect()
W = fd.wide(conn)
conn.rollback()
print("the wide table W: %d rows, %d columns" % W.shape)
found = fd.find_fds(W)
print("FDs with one attribute on each side that hold in the data (%d), as a minimal cover:" % len(found))
fd.show(fd.minimal_cover(found))
F = fd.parse(fd.RULES)
print("the rules (what must hold, not only what happens to hold):")
fd.show(F)
R = frozenset(W.columns)
print("keys of W:", ["{" + ", ".join(sorted(k)) + "}" for k in fd.keys(R, F)])
print("minimal cover of the rules:")
fd.show(fd.minimal_cover(F))
D = fd.bcnf(R, F)
print("BCNF decomposition (%d tables), lossless: %s, FDs lost: %d" % (len(D), fd.lossless(R, F, D),
                                                                     len(fd.not_preserved(F, D))))
for P in D:
    print("   ", "(" + ", ".join(sorted(P)) + ")")
print("3NF synthesis gives the same tables:", fd.synthesize(R, F) == D)

# what the decomposition stores: each part holds its distinct rows
print()
print("%-54s %7s %8s" % ("table", "rows", "values"))
total = 0
sizes = []
for P in D:
    t = W[sorted(P)].drop_duplicates()
    total += t.size
    sizes.append(("(" + ", ".join(sorted(P)) + ")", t.size))
    print("%-54s %7d %8d" % (", ".join(sorted(P))[:54], len(t), t.size))
print("%-54s %7d %8d" % ("W itself", len(W), W.size))
print("the five tables hold %d values, %.0f%% of W's %d" % (total, 100 * total / W.size, W.size))
top = W.groupby("tag").size().sort_values(ascending=False)
print("in W, the name of %s is stored %d times: renaming it means changing %d rows" % (top.index[0], top.iloc[0],
                                                                                         top.iloc[0]))

# NULLs: the theory assumes there are none
lost = W[W.food_group.notna() & W.food_subgroup.isna()].code.nunique()
print()
print("products in W with a food group but no subgroup: %d (code -> food_group was dropped from the cover, so the"
      " five tables lose their group)" % lost)
with conn.cursor() as cur:
    cur.execute("CREATE SCHEMA IF NOT EXISTS l06")
    cur.execute("DROP TABLE IF EXISTS l06.w")
    cur.execute("CREATE TABLE l06.w AS " + fd.WIDE_SQL)
    for i, P in enumerate(D):
        cur.execute("DROP TABLE IF EXISTS l06.t%d" % i)
        cur.execute("CREATE TABLE l06.t%d AS SELECT DISTINCT %s FROM l06.w" % (i, ", ".join(sorted(P))))
    cur.execute("SELECT count(*) FROM " + " NATURAL JOIN ".join("l06.t%d" % i for i in range(len(D))))
    back = cur.fetchone()[0]
conn.commit()
print("NATURAL JOIN of the five tables in SQL: %d rows of W's %d (a NULL in a join column matches nothing)"
      % (back, len(W)))

labplot.setup()
import matplotlib.pyplot as plt  # noqa: E402
fig, ax = plt.subplots(figsize=(7.0, 3.2))
names = [n.replace("(", "").replace(")", "") for n, _ in sizes] + ["W: all eleven columns"]
vals = [v for _, v in sizes] + [W.size]
ax.barh(names[::-1], vals[::-1], color=[labplot.PALETTE[3]] + [labplot.PALETTE[0]] * len(sizes))
for i, v in enumerate(vals[::-1]):
    ax.text(v, i, " %d" % v, va="center", fontsize=8)
ax.set_xlabel("values stored (rows x columns)")
ax.set_title("The wide table and its five BCNF tables")
ax.grid(axis="y", visible=False)
print("saved", labplot.save(fig, "lab06_values"))
