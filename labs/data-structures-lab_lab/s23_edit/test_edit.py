"""test_edit.py: tests of edit.py (Session 23). The random tests use the same seeds as test_edit.c and must find the
same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from edit import edit_table, edit_align, edit_two_rows, edit_show  # noqa: E402


def valid(a, b, ops, d):
    """ops turns a into b: '=' on equal elements, 'S' on different ones, both sequences are used up, and d of the
    columns are not '='."""
    i = j = 0
    for op in ops:
        if op in "=S":
            if i >= len(a) or j >= len(b) or (a[i] == b[j]) != (op == "="):
                return False
            i, j = i + 1, j + 1
        elif op == "D":
            i += 1
        elif op == "I":
            j += 1
        else:
            return False
    return i == len(a) and j == len(b) and sum(op != "=" for op in ops) == d


def random_dna(r, n):
    return "".join("acgt"[r.below(4)] for _ in range(n))


def dist(a, b):
    return edit_table(a, b)[len(a)][len(b)]


# the example of Lecture 34: kitten to sitting takes 3 edits, s for k, i for e and an inserted g
D = edit_table("kitten", "sitting")
check_eq((D[6][7], D[1][1], D[6][6], edit_align(D, "kitten", "sitting"), edit_two_rows("kitten", "sitting")),
         (3, 1, 2, "S===S=I", 3), "kitten and sitting")
check_eq(edit_show("kitten", "sitting", "S===S=I"), "k i t t e n -\ns i t t i n g\nS = = = S = I", "edit_show")

# two more pairs, and empty strings
D = edit_table("intention", "execution")
check(D[9][9] == 5 and valid("intention", "execution", edit_align(D, "intention", "execution"), 5), "intention")
check_eq(edit_align(edit_table("sunday", "saturday"), "sunday", "saturday"), "=II=S===", "sunday and saturday")
check_eq([edit_align(edit_table(a, b), a, b) for a, b in (("", "abc"), ("abc", ""), ("", ""))], ["III", "DDD", ""],
         "empty strings")

# lists of words, which work unchanged: one substitution and one deletion
ref, hyp = "the cat sat on the mat".split(), "the cat lay on mat".split()
D = edit_table(ref, hyp)
check_eq((D[6][5], edit_align(D, ref, hyp), edit_two_rows(ref, hyp)), (2, "==S=D=", 2), "lists of words")

# random strings of DNA of lengths 0 to 12: two rows agree with the table, the alignment is valid, and the distance
# has the properties of a distance
r = Rng(88)
total = bad = 0
for t in range(300):
    a = random_dna(r, r.below(13))
    b = random_dna(r, r.below(13))
    c = random_dna(r, r.below(13))
    D = edit_table(a, b)
    d = D[len(a)][len(b)]
    if not valid(a, b, edit_align(D, a, b), d) or edit_two_rows(a, b) != d or dist(b, a) != d:
        bad += 1
    if not abs(len(a) - len(b)) <= d <= max(len(a), len(b)) or dist(a, c) > d + dist(b, c):
        bad += 1
    total += d
check_eq((bad, total), (0, 1854), "300 random triples")
sys.exit(report("test_edit"))
