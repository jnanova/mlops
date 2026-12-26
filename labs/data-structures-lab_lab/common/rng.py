"""rng.py: the random numbers of the lab. SplitMix64, written the same way in rng.h, so that a C program and a
Python program given the same seed make exactly the same input data.

    r = Rng(seed); r.next() -> 64-bit int; r.below(n) -> int in 0 .. n-1; r.shuffle(a) shuffles the list a in place
"""
MASK = (1 << 64) - 1


class Rng:
    def __init__(self, seed):
        self.state = seed & MASK

    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
        return z ^ (z >> 31)

    def below(self, n):
        limit = MASK - (MASK % n)          # the C version: UINT64_MAX - UINT64_MAX % n
        while True:
            x = self.next()
            if x < limit:
                return x % n

    def shuffle(self, a):
        """Fisher-Yates, from the end, as rng_shuffle in the C programs that need it."""
        for i in range(len(a) - 1, 0, -1):
            j = self.below(i + 1)
            a[i], a[j] = a[j], a[i]
