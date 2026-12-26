"""bench_dynarray.py: the dynamic array of dynarray.py against Python's list, and how the list grows (Session 5)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from dynarray import DynArray, da_push  # noqa: E402


def fill(growth, n):
    d = DynArray(growth, 1000)
    for i in range(n):
        da_push(d, i)
    return d


def fill_list(n):
    a = []
    for i in range(n):
        a.append(i)
    return a


print("%-12s %9s %7s %10s %9s" % ("growth", "n", "grows", "copies/n", "ns/push"))
for growth in ("double", "add"):
    for n in (10000, 100000, 1000000):
        if growth == "add" and n > 100000:
            continue                           # 5 * 10^8 copies in a Python loop: minutes
        t = best_of(3, fill, growth, n)
        d = fill(growth, n)
        print("%-12s %9d %7d %10.2f %9.1f" % (growth if growth == "double" else "add 1000", n, d.grows,
                                              d.copies / n, 1e9 * t / n))
for n in (10000, 100000, 1000000):
    t = best_of(3, fill_list, n)
    print("%-12s %9d %7s %10s %9.1f" % ("list.append", n, "", "", 1e9 * t / n))

print()
print("The capacities of a Python list as it grows by append:")
# TODO 5.9: Append 0, 1, 2, ... to a list and print the capacity each time it changes (from sys.getsizeof)
print("(step 5.9)")
