"""bench_lcs.py: the longest common subsequence measured in Python (Session 23), as bench_lcs.c with smaller sizes:
the table of the example of Lecture 34, the differences between two versions of a text, line by line, and the LCS
of random strings of DNA."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from rng import Rng  # noqa: E402
from lcs import lcs_table, lcs_trace  # noqa: E402

NL, LW = 12, 4
X, Y = "ABCBDAB", "BDCABA"
c = lcs_table(X, Y)
z = "".join(lcs_trace(c, X, Y))
print("the table of Lecture 34: c[i][j] for the first i letters of %s and the first\nj letters of %s" % (X, Y))
print("      " + "".join(" " + ch for ch in Y))
for i in range(len(X) + 1):
    print("  %s " % (X[i - 1] if i else " ") + "".join(" %d" % e for e in c[i]))
print("an LCS, read back from the corner: %s" % z)

# two versions of a text: the first NL lines of the corpus (their first LW words); the second version deletes,
# changes and adds lines at random. Python compares the lines themselves: no codes are needed.
with open(os.path.join(HERE, "..", "data", "corpus.txt")) as f:
    corpus = [" ".join(line.split()[:LW]) for _, line in zip(range(100 + NL), f)]
v1, extra = corpus[:NL], corpus[100:]
v2 = []
r = Rng(126)
for i in range(NL):
    u = r.below(10)
    if u < 2:
        continue                                        # deleted
    v2.append(v1[i].rsplit(" ", 1)[0] if u == 2 else v1[i])   # changed: its last word dropped
    if r.below(6) == 0:
        v2.append(extra[i])                             # a new line after it
cd = lcs_table(v1, v2)
m, n = len(v1), len(v2)
print("\ntwo versions of a text, %d and %d lines, with %d lines in common; the differences as\n"
      "diff shows them, read back from the LCS table (-: first only, +: second only)" % (m, n, cd[m][n]))
out, i, j = [], m, n
while i > 0 or j > 0:           # the walk of lcs_trace, keeping every line; ties go left, so that a line removed
    if i > 0 and j > 0 and v1[i - 1] == v2[j - 1]:     # is printed before a line added
        out.append("    " + v1[i - 1])
        i, j = i - 1, j - 1
    elif j > 0 and (i == 0 or cd[i][j - 1] >= cd[i - 1][j]):
        out.append("  + " + v2[j - 1])
        j -= 1
    else:
        out.append("  - " + v1[i - 1])
        i -= 1
print("\n".join(reversed(out)))

print("\nthe LCS of two random strings of DNA of n letters each; median of 3 runs")
print("%8s %8s %8s %12s %12s %12s" % ("n", "LCS", "LCS/n", "ms", "ns/entry", "table MB"))
r = Rng(92)
for n in (250, 500, 1000, 2000):
    x = "".join("acgt"[r.below(4)] for _ in range(n))
    y = "".join("acgt"[r.below(4)] for _ in range(n))
    t = best_of(3, lcs_table, x, y)
    if n == 1000:
        tab, peak = peak_memory(lcs_table, x, y)
    L = lcs_table(x, y)[n][n]
    print("%8d %8d %8.3f %12.2f %12.2f %12s" % (n, L, L / n, 1e3 * t, 1e9 * t / (n + 1) ** 2,
                                               "%.1f" % (peak / 1e6) if n == 1000 else "-"))
print("(table MB: the memory of the table of lists for n = 1000, measured by tracemalloc)")
print()
