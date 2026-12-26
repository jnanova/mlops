"""dedup.py: removing exact duplicates with hashing, and (an extension) a Bloom filter, in Python (Session 11), as in
dedup.c. Python's own set would do the first job in one line; here the set is a dict from the 64-bit hash of a line
to the numbers of the lines kept with that hash, so that texts are compared only when their hashes are equal."""

MASK = (1 << 64) - 1


def hash64(s):
    h = 14695981039346656037
    for b in s.encode():
        h = ((h ^ b) * 1099511628211) & MASK
    return h


def dedup(lines, stats=None):
    """keep[i] is True if lines[i] is the first line with its text."""
    keep, by_hash, cmp = [], {}, 0
    # TODO 11.9: For each line: look up the lines kept with the same hash; compare texts; keep it if none is equal
    if stats is not None:
        stats["compares"] = cmp
    return keep


class Bloom:
    def __init__(self, m, k):
        self.bits = bytearray((m + 7) // 8)
        self.m, self.k = m, k


def bit_of(b, h, i):
    h1, h2 = h & 0xFFFFFFFF, (h >> 32) | 1
    return (h1 + i * h2) % b.m


def bloom_add(b, s):
    # TODO 11.10: (extension) Set the k bits of s
    pass


def bloom_test(b, s):
    # TODO 11.11: (extension) s may have been added only if all its k bits are set
    return True
