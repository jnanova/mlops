"""bench_stats.py: how long does Python take to add up ten million ints? (Session 1)"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from stats import total  # noqa: E402

N = 10_000_000
data = [i % 1000 for i in range(N)]
# TODO 1.8: Time the loop of total() and the built-in sum() with best_of
