# canteen_check.py - written in a hurry for the first committee meeting. Works, mostly.
import csv, sys

f = "data/products.csv"
if len(sys.argv) > 1:
    f = sys.argv[1]
ok = 0; lim = 0; bad = 0; unk = 0
res = []

def chk(r):
    global ok, lim, bad, unk
    k = r["kind"]
    if k == "":
        unk = unk + 1
        return "?"
    s = r["sugars"]; sa = r["salt"]; fa = r["fat"]; sf = r["saturated_fat"]
    if sa == "": sa = 0
    if s == "": s = 0
    if fa == "": fa = 0
    if sf == "": sf = 0
    n = 0
    if k == "food":
        if float(s) >= 22.5: n = n + 1
        if float(sa) > 1.5: n = n + 1
        if float(fa) > 17.5: n = n + 1
        if float(sf) > 5: n = n + 1
        if n == 0:
            ok = ok + 1; return "OK"
        elif n == 1:
            lim = lim + 1; return "LIMIT"
        else:
            bad = bad + 1; return "NO"
    else:
        if float(s) > 11.25:
            bad = bad + 1; return "NO"
        if float(sa) > 0.75: n = n + 1
        if float(fa) > 8.75: n = n + 1
        if float(sf) > 2.5: n = n + 1
        if n == 0:
            ok = ok + 1; return "OK"
        elif n == 1:
            lim = lim + 1; return "LIMIT"
        else:
            bad = bad + 1; return "NO"

for r in csv.DictReader(open(f)):
    res.append((r["code"], r["name"], chk(r)))

for x in res:
    print(x[0], x[1], x[2])
print("OK", ok, "LIMIT", lim, "NO", bad, "?", unk)
