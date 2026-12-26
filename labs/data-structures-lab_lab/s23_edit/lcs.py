"""lcs.py: the longest common subsequence by a table, read back (Session 23), as lcs.c. x and y may be any sequences
whose elements can be compared with ==: strings, lists of words, lists of lines."""


def lcs_table(x, y):
    """The table of Lecture 34 as a list of len(x) + 1 rows: c[i][j] is the length of an LCS of x[:i] and y[:j]."""
    m, n = len(x), len(y)
    c = [[0] * (n + 1) for _ in range(m + 1)]
    # TODO 23.6: Row by row: on equal elements, one more than the entry up and to the left; else the larger of the entry above and the one on the left
    raise NotImplementedError("TODO 23.6")
    return c


def lcs_trace(c, x, y):
    """One LCS as a list, read back from the table; ties go up, as in Lecture 34 (BCBA for ABCBDAB and BDCABA)."""
    out = []
    # TODO 23.7: From (m, n) while i > 0 and j > 0: on equal elements, append it and go up-left; else go up if the entry above is at least the one on the left, else left; then reverse
    raise NotImplementedError("TODO 23.7")
    return out
