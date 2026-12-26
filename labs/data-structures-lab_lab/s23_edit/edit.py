"""edit.py: the edit distance by a table, a best alignment read back, and the distance in two rows (Session 23), as
edit.c. a and b may be any sequences whose elements can be compared with ==, so the same functions compare the
letters of two words and the words of two sentences."""


def edit_table(a, b):
    """The table of Lecture 34 as a list of len(a) + 1 rows: D[i][j] is the edit distance of a[:i] and b[:j]."""
    m, n = len(a), len(b)
    D = [[0] * (n + 1) for _ in range(m + 1)]
    # TODO 23.8: Row 0 and column 0: insertions and deletions from the empty prefix; then each entry is the least of the three ways to reach it
    raise NotImplementedError("TODO 23.8")
    return D


def edit_align(D, a, b):
    """A best alignment, read back from the table, as a string with one letter for each column: '=' a match,
    'S' a substitution, 'D' the deletion of an element of a, 'I' the insertion of an element of b."""
    ops = []
    # TODO 23.9: From (m, n) to (0, 0): up-left if the entry came from there, else up (a deletion) if it came from above, else left (an insertion); then reverse
    raise NotImplementedError("TODO 23.9")
    return "".join(ops)


def edit_two_rows(a, b):
    """The edit distance alone, in two rows of len(b) + 1 numbers."""
    # TODO 23.10: prev holds row i-1: build row i as a new list from prev, as the table does, and make it prev; at the end prev is row m
    raise NotImplementedError("TODO 23.10")


def edit_show(a, b, ops, sep=" "):
    """The alignment ops of a and b as three lines: a, b and the operations, with each column as wide as its widest
    element; a missing element is shown as dashes."""
    top, bot, mid, i, j = [], [], [], 0, 0
    for op in ops:
        x = "-" if op == "I" else str(a[i])
        y = "-" if op == "D" else str(b[j])
        i, j = i + (op != "I"), j + (op != "D")
        w = max(len(x), len(y))
        top.append(x.ljust(w, "-" if x == "-" else " "))
        bot.append(y.ljust(w, "-" if y == "-" else " "))
        mid.append(op.ljust(w))
    return "\n".join(sep.join(r).rstrip() for r in (top, bot, mid))
