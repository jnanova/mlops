"""bench_lru.py: the hit rates of bench_lru.c with lru.py (the same numbers), and the time per request of our cache,
an LRU cache built on collections.OrderedDict, and functools.lru_cache (Session 11)."""
import functools
import os
import sys
from collections import OrderedDict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from lru import Lru, lru_access  # noqa: E402

req = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "requests.txt")).read().split()


def ours(cap):
    c = Lru(cap)
    for k in req:
        lru_access(c, k)
    return c.hits


# TODO 11.12: Write ordered(cap): the same cache with an OrderedDict (move_to_end on a hit, popitem(last=False) to evict)
def ordered(cap):
    return 0


def library(cap):
    @functools.lru_cache(maxsize=cap)
    def result(key):
        return key                             # stands for an expensive computation, such as a model's answer
    for k in req:
        result(k)
    return result.cache_info().hits


print("%d requests" % len(req))
print("%9s %10s %11s %13s %13s" % ("capacity", "hit rate", "ours ns", "OrderedDict", "lru_cache"))
for cap in (10, 50, 100, 500, 1000, 2000, 5000):
    h = ours(cap)
    assert h == ordered(cap) == library(cap)
    t = [1e9 * best_of(3, f, cap) / len(req) for f in (ours, ordered, library)]
    print("%9d %9.1f%% %11.0f %13.0f %13.0f" % (cap, 100 * h / len(req), t[0], t[1], t[2]))
