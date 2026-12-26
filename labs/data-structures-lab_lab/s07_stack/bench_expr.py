"""bench_expr.py: converting and evaluating long expressions in Python (Session 7); the same expressions as
bench_expr.c, so the values and depths must agree."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from bench import best_of  # noqa: E402
from rng import Rng  # noqa: E402
from expr import to_postfix, eval_postfix  # noqa: E402


def make_expr(n, seed):
    r, out, depth = Rng(seed), [], 0
    for i in range(n):
        if r.below(4) == 0:
            out.append("(")
            depth += 1
        out.append(str(1 + r.below(9)))
        if depth > 0 and r.below(3) == 0:
            out.append(")")
            depth -= 1
        if i + 1 < n:
            out.append(" + " if r.below(2) else " - ")
    out.append(")" * depth)
    return "".join(out)


def run(s, st):
    return eval_postfix(to_postfix(s), st)


print("%9s %12s %8s %10s" % ("numbers", "value", "depth", "ns/number"))
for n in (10000, 100000, 1000000):
    s = make_expr(n, 7)
    st = {}
    t = best_of(3, run, s, st)
    print("%9d %12d %8d %10.1f" % (n, run(s, st), st["depth"], 1e9 * t / n))
