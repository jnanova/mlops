"""coins.py: making change with the fewest coins, three ways (Session 22), as coins.c. The coins d are distinct values
of at least 1, in increasing order, each usable any number of times. INF stands for "cannot be paid"; cnt is a
record with a field calls, as the pointer long long *calls of the C functions."""
import math

INF = math.inf


class Counter:
    def __init__(self):
        self.calls = 0


def coins_naive(d, a, cnt):
    """The fewest coins that pay a, by the recursion of Lecture 35 run as it stands."""
    cnt.calls += 1
    if a == 0:
        return 0
    best = INF
    # TODO 22.6: For each coin c <= a: solve a - c by a recursive call; one more coin may beat best
    raise NotImplementedError("TODO 22.6")
    return best


def coins_memo(d, a, memo, cnt):
    """The same with a memo, a dictionary from an amount to its answer (empty at the first call)."""
    cnt.calls += 1
    # TODO 22.7: If a is in memo, return its answer; else solve a with memoised calls and store the answer
    raise NotImplementedError("TODO 22.7")


def coins_table(d, A):
    """Bottom up: the lists C (the fewest coins for each amount 0..A, INF if none) and last (the last coin of a best
    payment, 0 for amount 0 or if the amount cannot be paid)."""
    C, last = [0] + [INF] * A, [0] * (A + 1)
    # TODO 22.8: For x = 1..A in increasing order: C[x] = 1 + the least C[x - c] over the coins c that fit; last[x] = that coin
    raise NotImplementedError("TODO 22.8")
    return C, last


def coins_trace(last, a):
    """The coins of a best payment of a, read back from last; None if a cannot be paid."""
    out = []
    while a > 0:                        # the last coin, then a best payment of the rest
        if not 1 <= last[a] <= a:
            return None                 # a cannot be paid
        out.append(last[a])
        a -= last[a]
    return out


def coins_greedy(d, a):
    """The greedy rule: the largest coin that fits, again and again; INF if it gets stuck."""
    n = 0
    for c in reversed(d):
        n += a // c
        a %= c
    return n if a == 0 else INF
