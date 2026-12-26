"""gentrace.py: three traces of allocation calls, made from the products table (given).
    python3 gentrace.py ../data/products.csv out       writes out/names.trace, out/grow.trace, out/random.trace

names   a string for each of 6000 product names; every other one freed; then 4000 more names, chosen at random
grow    200 growing arrays (realloc, doubling from 16 to 4096 numbers), each among names that stay
random  30000 calls: malloc of 8 to 8192 bytes (more small than large) or free of a random live block
The random numbers come from a fixed seed, so the traces are the same every time."""
import csv
import math
import os
import random
import sys

names = [r["product_name"] for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))]
out = sys.argv[2]
os.makedirs(out, exist_ok=True)


def write(name, ops):
    with open(os.path.join(out, name + ".trace"), "w") as f:
        f.write("# %s\n" % name)
        f.writelines(ops)
    print("gentrace: %s.trace, %d calls" % (name, len(ops)))


rng = random.Random(401)
ops = ["a %d %d\n" % (i, len(names[i].encode()) + 1) for i in range(6000)]
ops += ["f %d\n" % i for i in range(1, 6000, 2)]
ops += ["a %d %d\n" % (6000 + i, len(rng.choice(names).encode()) + 1) for i in range(4000)]
write("names", ops)

ops, nid = [], 0
for t in range(200):
    arr, cap = nid, 16
    nid += 1
    ops.append("a %d %d\n" % (arr, cap * 8))
    while cap < 4096:
        for _ in range(3):              # a few names read between two growths of the array
            ops.append("a %d %d\n" % (nid, len(names[nid % len(names)].encode()) + 1))
            nid += 1
        cap *= 2
        ops.append("r %d %d\n" % (arr, cap * 8))
    ops.append("f %d\n" % arr)
write("grow", ops)

ops, live, nid = [], [], 0
for _ in range(30000):
    if live and rng.random() < 0.45:
        k = live.pop(rng.randrange(len(live)))
        ops.append("f %d\n" % k)
    else:
        size = int(math.exp(rng.uniform(math.log(8), math.log(8192))))
        ops.append("a %d %d\n" % (nid, size))
        live.append(nid)
        nid += 1
write("random", ops)
