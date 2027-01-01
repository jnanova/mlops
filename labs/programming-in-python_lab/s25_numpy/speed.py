"""The sum of the squares of a million numbers: with a loop over a list, and with an array."""
import timeit

import numpy as np

n = 1_000_000
numbers = [k / n for k in range(n)]
array = np.array(numbers)


def with_loop():
    total = 0.0
    for x in numbers:
        total = total + x * x
    return total


def with_array():
    return (array * array).sum()


print(f"loop:  {with_loop():.6f}")
print(f"array: {with_array():.6f}")
# timeit.repeat calls the function five times and gives a list of five times in seconds
a = min(timeit.repeat(with_loop, number=1, repeat=5))
b = min(timeit.repeat(with_array, number=1, repeat=5))
print(f"loop {a * 1000:.1f} ms, array {b * 1000:.2f} ms: the array is about {a / b:.0f} times as fast")
