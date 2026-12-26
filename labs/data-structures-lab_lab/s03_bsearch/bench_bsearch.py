"""bench_bsearch.py: binary search in Python against bisect and a linear scan (Session 3)."""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from bsearch import lower_bound  # noqa: E402

print("%9s %18s %18s %18s" % ("n", "ours ns/search", "bisect ns/search", "linear ns/search"))
for n in [1000, 16000, 256000, 4096000]:
    a = list(range(0, 2 * n, 2))
    r = Rng(5)
    q = [r.below(2 * n) for _ in range(1000)]
    t1 = best_of(5, lambda: [lower_bound(a, x) for x in q])
    t2 = best_of(5, lambda: [bisect.bisect_left(a, x) for x in q])
    if n <= 16000:
        t3 = best_of(3, lambda: [next((i for i, v in enumerate(a) if v >= x), n) for x in q])
        lin = "%18.0f" % (1e9 * t3 / 1000)
    else:
        lin = "%18s" % "(too slow)"
    print("%9d %18.0f %18.0f %s" % (n, 1e9 * t1 / 1000, 1e9 * t2 / 1000, lin))
