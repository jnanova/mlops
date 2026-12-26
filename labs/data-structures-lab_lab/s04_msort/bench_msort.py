"""bench_msort.py: merge sort in Python against sorted(): time and memory (Session 4)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of, peak_memory  # noqa: E402
from rng import Rng  # noqa: E402
from msort import msort  # noqa: E402

print("%9s %12s %12s %16s %16s" % ("n", "msort (s)", "sorted (s)", "msort peak (MB)", "sorted peak (MB)"))
for n in [125000, 250000, 500000, 1000000]:
    r = Rng(1)
    a = [r.below(1000000000) for _ in range(n)]
    tm = best_of(3, msort, a)
    ts = best_of(3, sorted, a)
    _, pm = peak_memory(msort, a)
    _, ps = peak_memory(sorted, a)
    print("%9d %12.3f %12.3f %16.1f %16.1f" % (n, tm, ts, pm / 1e6, ps / 1e6))
