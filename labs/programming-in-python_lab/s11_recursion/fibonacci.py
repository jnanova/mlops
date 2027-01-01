"""The cost of a careless recursion: the calls that fib(n) makes, and the time it takes."""
import time

from recursion import fib, fib_calls

for n in range(5, 31, 5):
    start = time.perf_counter()              # the time now, in seconds
    value = fib(n)
    ms = 1000 * (time.perf_counter() - start)
    print(f"fib({n:2}) = {value:7}   calls: {fib_calls(n):8}   time: {ms:7.2f} ms")
