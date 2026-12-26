"""bench.py: timing and memory measurement for the lab (Python standard library only).

    best_of(reps, f, *args)      runs f(*args) reps times and returns the median time in seconds
    peak_memory(f, *args)        runs f(*args) under tracemalloc and returns (result, peak bytes allocated)
    doubling(sizes, make, run)   for each n: x = make(n), t = median time of run(x); prints a table with the
                                 ratio of each time to the one before, and returns [(n, t), ...]
Importing bench also makes a step of a starter file that is not written yet (it raises NotImplementedError) end the
benchmark with one line that names the step.
"""
import os
import statistics
import sys
import time
import tracemalloc


def best_of(reps, f, *args):
    times = []
    for _ in range(reps):
        t0 = time.perf_counter()
        f(*args)
        times.append(time.perf_counter() - t0)
    return statistics.median(times)


def peak_memory(f, *args):
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        base = tracemalloc.get_traced_memory()[0]
        result = f(*args)
        peak = tracemalloc.get_traced_memory()[1] - base
    finally:
        tracemalloc.stop()
    return result, peak


def doubling(sizes, make, run, reps=5, label="time"):
    rows, prev = [], None
    print("%10s %14s %8s" % ("n", label + " (s)", "ratio"))
    for n in sizes:
        x = make(n)
        t = best_of(reps, run, x)
        ratio = "" if prev is None else "%.2f" % (t / prev)
        print("%10d %14.6f %8s" % (n, t, ratio))
        rows.append((n, t))
        prev = t
    return rows


def _stop_at_todo(kind, value, tb):
    """A step of the starter that is not written yet raises NotImplementedError("TODO 13.6"): say so in one line."""
    if issubclass(kind, NotImplementedError):
        print("%s: stopped at %s, which is not written yet" % (os.path.basename(sys.argv[0]), value))
        sys.exit(1)
    sys.__excepthook__(kind, value, tb)


sys.excepthook = _stop_at_todo
