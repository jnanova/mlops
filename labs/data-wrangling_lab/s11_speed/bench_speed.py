"""bench_speed.py (Session 11): measures the three ways of computing energy, and the formats of the release.
Prints the best of several runs of each (time.perf_counter), and the sizes of the files."""
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pandas as pd  # noqa: E402

import labdata  # noqa: E402
import pipeline as P  # noqa: E402


def best(f, *args, repeat=5):
    """The shortest of repeat runs of f(*args), in seconds."""
    times = []
    for _ in range(repeat):
        t = time.perf_counter()
        f(*args)
        times.append(time.perf_counter() - t)
    return min(times)


p = labdata.load_release()
print("energy from fat, carbohydrates and protein for %d products (best of 5):" % len(p))
ways = (("Python loop (itertuples)", P.atwater_loop), ("DataFrame.apply", P.atwater_apply),
        ("whole columns", P.atwater_vector))
times = {name: best(f, p) for name, f in ways}
for name, t in times.items():
    print("  %-26s %9.3f ms  %8.1f ns per product  %6.0f x the time of whole columns"
          % (name, 1000 * t, 1e9 * t / len(p), t / times["whole columns"]))
print("\nthe same table in three formats:")
with tempfile.TemporaryDirectory() as d:
    files = {"CSV": ("products.csv", lambda x: p.to_csv(x, index=False), lambda x: pd.read_csv(x, dtype={"code": str})),
             "CSV, gzipped": ("products.csv.gz", lambda x: p.to_csv(x, index=False),
                              lambda x: pd.read_csv(x, dtype={"code": str})),
             "Parquet": ("products.parquet", lambda x: p.to_parquet(x, index=False), pd.read_parquet)}
    for name, (fn, write, read) in files.items():
        path = os.path.join(d, fn)
        tw = best(write, path, repeat=3)
        tr = best(read, path, repeat=3)
        back = read(path)
        same = back["food_group"].dtype == p["food_group"].dtype and back["created"].dtype.kind == "M"
        print("  %-13s %7.2f MB   write %6.1f ms   read %6.1f ms   types kept: %s"
              % (name, os.path.getsize(path) / 1e6, 1000 * tw, 1000 * tr, "yes" if same else "no"))
