"""test_lcs.py: tests of lcs.py (Session 23). The random tests use the same seeds as test_lcs.c and must find the
same totals."""
import os
import sys
from itertools import combinations
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from lcs import lcs_table, lcs_trace  # noqa: E402


def is_subseq(z, y):
    """z is a subsequence of y."""
    it = iter(y)
    return all(e in it for e in z)      # each 'in' moves the iterator past the element it finds


def lcs_brute(x, y):
    """The length of an LCS by trying the subsequences of x, longest first, as a check."""
    for k in range(len(x), 0, -1):
        if any(is_subseq(s, y) for s in combinations(x, k)):
            return k
    return 0


def random_dna(r, n):
    return "".join("acgt"[r.below(4)] for _ in range(n))


# the example of Lecture 34: an LCS of ABCBDAB and BDCABA has length 4, and the trace back gives BCBA
c = lcs_table("ABCBDAB", "BDCABA")
check_eq((c[7][6], c[1][3], c[1][4], "".join(lcs_trace(c, "ABCBDAB", "BDCABA"))), (4, 0, 1, "BCBA"), "Lecture 34")

# empty strings, equal strings, nothing in common; and lists of words, which work unchanged
check_eq([lcs_trace(lcs_table(x, y), x, y) for x, y in (("", "abc"), ("abc", "abc"), ("abc", "def"))],
         [[], ["a", "b", "c"], []], "small cases")
s1, s2 = "the cat sat on the mat".split(), "the cat lay on a mat".split()
check_eq(lcs_trace(lcs_table(s1, s2), s1, s2), ["the", "cat", "on", "mat"], "lists of words")

# random strings of DNA of lengths 0 to 12: the table against a search of the subsequences, and the list read back
# is a common subsequence of that length
r = Rng(87)
total = bad = 0
for t in range(300):
    x = random_dna(r, r.below(13))
    y = random_dna(r, r.below(13))
    c = lcs_table(x, y)
    z = lcs_trace(c, x, y)
    L = c[len(x)][len(y)]
    if L != lcs_brute(x, y) or len(z) != L or not is_subseq(z, x) or not is_subseq(z, y):
        bad += 1
    total += L
check_eq((bad, total), (0, 775), "300 random pairs")
sys.exit(report("test_lcs"))
