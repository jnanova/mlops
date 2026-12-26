"""show_schema.py (Lab 2): the schema food as the catalogue describes it, and the refusals of the rejected products.

Prints every table of food with its rows, its primary key and its foreign keys, and then a table of the rules that
the release found broken against the constraint that refused each product.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402
import rejects  # noqa: E402

conn = labdb.connect()
print("The schema food")
print("%-18s %7s  %-22s %s" % ("table", "rows", "primary key", "foreign keys"))
for (t,) in labdb.rows(conn, "SELECT table_name FROM information_schema.tables WHERE table_schema = 'food' "
                             "ORDER BY table_name"):
    n = labdb.scalar(conn, "SELECT count(*) FROM food.%s" % t)
    pk = labdb.scalar(conn, "SELECT string_agg(a.attname, ', ' ORDER BY k.n) FROM pg_constraint c CROSS JOIN LATERAL "
                            "unnest(c.conkey) WITH ORDINALITY k(attnum, n) JOIN pg_attribute a ON a.attrelid = "
                            "c.conrelid AND a.attnum = k.attnum WHERE c.conrelid = ('food.' || %s)::regclass AND "
                            "c.contype = 'p'", (t,))
    fks = [r[0].replace("FOREIGN KEY ", "").replace("REFERENCES food.", "-> ")
           for r in labdb.rows(conn, "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = "
                                     "('food.' || %s)::regclass AND contype = 'f' ORDER BY 1", (t,))]
    print("%-18s %7d  %-22s %s" % (t, n, pk, "; ".join(fks)))

got = rejects.try_rejected(conn)
rules = {}
for code, rule in labdb.rows(conn, "SELECT code, rule FROM release.rejects"):
    rules.setdefault(code, []).append(rule)
pairs = Counter(("+".join(sorted(rules[c])), got[c]) for c in got)
print()
print("The %d rejected products offered to food.product" % len(got))
print("%-20s %-12s %5s" % ("rules broken", "refused by", "count"))
for (r, k), n in sorted(pairs.items(), key=lambda x: (-x[1], x[0])):
    print("%-20s %-12s %5d" % (r, k, n))
