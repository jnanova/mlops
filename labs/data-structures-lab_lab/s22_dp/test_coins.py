"""test_coins.py: tests of coins.py (Session 22). The random tests use the same seeds as test_coins.c and must find
the same totals."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "common"))
from labtest import check, check_eq, report  # noqa: E402
from rng import Rng  # noqa: E402
from coins import INF, Counter, coins_naive, coins_memo, coins_table, coins_trace, coins_greedy  # noqa: E402

# the coins 1, 3, 4 of Lecture 35: the fewest coins for 0..12, and 6 = 3 + 3, where greedy pays 4 + 1 + 1
d = [1, 3, 4]
C, last = coins_table(d, 12)
check_eq(C, [0, 1, 2, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3], "the table of 1, 3, 4")
check_eq((coins_trace(last, 6), coins_greedy(d, 6)), ([3, 3], 3), "6 = 3 + 3; greedy takes 3 coins")
cnt = Counter()
check_eq((coins_naive(d, 6, cnt), cnt.calls), (2, 24), "coins_naive(6) and its calls")
cnt = Counter()
check_eq((coins_memo(d, 12, {}, cnt), cnt.calls), (3, 32), "coins_memo(12) and its calls")

# the coins and notes of India: 289 takes seven pieces, 200 + 50 + 20 + 10 + 5 + 2 + 2
C, last = coins_table([1, 2, 5, 10, 20, 50, 100, 200, 500], 1000)
check_eq((sorted(coins_trace(last, 289)), C[1000]), ([2, 2, 5, 10, 20, 50, 200], 2), "India")

# amounts that cannot be paid with 5 and 10; the amount 0
C, last = coins_table([5, 10], 23)
check_eq((C[3], coins_trace(last, 23), C[20], coins_naive([5, 10], 7, Counter()), coins_trace(last, 0)),
         (INF, None, 2, INF, []), "5 and 10")

# 100 random coin systems (seed 85) of 1 to 5 coins up to 30: for every amount up to 25 the three methods agree,
# and every payment traced back pays the amount with that many coins
r, bad, total, tcalls = Rng(85), 0, 0, Counter()
for t in range(100):
    k, c = 1 + r.below(5), []
    for j in range(k):
        x = 1 + r.below(30)
        while x in c:                   # distinct values
            x = 1 + r.below(30)
        c.append(x)
    c.sort()
    C, last = coins_table(c, 25)
    memo = {}
    for x in range(26):
        a, b = coins_naive(c, x, tcalls), coins_memo(c, x, memo, tcalls)
        if a != C[x] or b != C[x]:
            bad += 1
        p = coins_trace(last, x)
        if (p is not None) != (C[x] != INF) or (p is not None and (len(p) != C[x] or sum(p) != x)):
            bad += 1
        total += 100 if C[x] == INF else C[x]
check_eq((bad, total, tcalls.calls), (0, 159152, 102831), "100 random coin systems")
report("test_coins")
