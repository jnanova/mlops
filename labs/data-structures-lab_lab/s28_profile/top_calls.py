"""top_calls.py: a short report of a callgrind profile (Session 28), from the output of callgrind_annotate.

    python3 top_calls.py callgrind.out [function ...]

prints the instructions of the whole run; the ten functions that executed the most instructions themselves (self
cost); and the instructions of the functions named, or else of the main functions of Session 28, together with all
that they call (inclusive cost).
Names are shortened: the folders are left out, and the versions of a C library function (such as memcpy, which the
library has in several forms for different processors) are counted together."""
import re
import subprocess
import sys

MAIN = ["kruskal", "kruskal_counting", "qsort", "counting_sort", "prim", "heap_push", "heap_pop", "dsu_union",
        "graph_build"]


def entries(out, inclusive):
    """The lines 'cost (share) file:function [object]' of callgrind_annotate, as (cost, function, file, object)."""
    cmd = ["callgrind_annotate", "--threshold=100", "--inclusive=" + ("yes" if inclusive else "no"), out]
    text = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout    # every function, all its cost
    total = int(re.search(r"([\d,]+) \(100\.0%\)\s+PROGRAM TOTALS", text).group(1).replace(",", ""))
    rows = []
    for line in text.split("\n"):
        m = re.match(r"\s*([\d,]+) \(\s*[\d.]+%\)\s+(\S+?):(\S+)(?: \[(.*)\])?$", line)
        if m:
            rows.append((int(m.group(1).replace(",", "")), m.group(3), m.group(2), m.group(4) or ""))
    return total, rows


def short(fn, path, obj):
    """A short name and where it comes from: the source file, or 'libc'."""
    fn = re.sub(r"'\d+$", "", fn)                       # f'2: the calls of f from inside f (recursion)
    fn = re.sub(r"\.part\.\d+$", "", fn)                # a part of f that the compiler split off
    m = re.match(r"_*(mem[a-z]+)_", fn)
    if m:
        fn = m.group(1)                                 # __memcpy_avx_unaligned_erms -> memcpy
    where = "libc" if "libc.so" in obj else path.split("/")[-1]
    return fn, where


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "callgrind.out"
    wanted = sys.argv[2:] or MAIN
    total, rows = entries(out, False)
    own, where = {}, {}
    for cost, fn, path, obj in rows:
        if fn.startswith("0x") or fn.startswith("(below main)"):
            continue                                    # addresses without a name, and the start-up code
        name, w = short(fn, path, obj)
        own[name] = own.get(name, 0) + cost
        if name not in where or w.endswith(".c"):
            where[name] = w
    print("callgrind: %s instructions in the whole run" % format(total, ","))
    print("the functions that executed the most instructions themselves:")
    print("  %6s %14s  %s" % ("share", "instructions", "function"))
    for name in sorted(own, key=lambda k: -own[k])[:10]:
        print("  %5.1f%% %14s  %s (%s)" % (100 * own[name] / total, format(own[name], ","), name, where[name]))
    _, rows = entries(out, True)
    incl = {}
    for cost, fn, path, obj in rows:
        if "'" in fn:
            continue                                    # recursive calls count their callers again
        name, _ = short(fn, path, obj)
        if name in wanted:
            incl[name] = max(incl.get(name, 0), cost)
    print("with all that they call:")
    shown = [n for n in wanted if n in incl]
    if not shown:
        print("  (none of %s was called)" % ", ".join(wanted))
    for i in range(0, len(shown), 2):
        print("  " + "    ".join("%-16s %12s %5.1f%%" % (n, format(incl[n], ","), 100 * incl[n] / total)
                                 for n in shown[i:i + 2]))


if __name__ == "__main__":
    main()
