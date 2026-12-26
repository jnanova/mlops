"""chain.py: a hash table of strings with separate chaining, in Python (Session 9), as in chain.c. Each chain is a
Python list of [key, count] pairs; the table doubles its buckets when the load factor goes above 1. A new pair goes to
the front of its chain, as a new entry does in chain.c, so that the two programs make the same comparisons."""

MASK = (1 << 64) - 1


def fnv1a(s):
    """The 64-bit FNV-1a hash of the bytes of s (s is a str of ASCII characters or bytes)."""
    # TODO 9.5: Start from the offset basis; for each byte, xor it in and multiply by the FNV prime, mod 2^64
    return 0


def byte_sum(s):
    return sum(s.encode())


class ChainTab:
    """The fields of the table of chain.h: a record, used by the functions below."""

    def __init__(self, m=8, hash=fnv1a):
        self.bucket = [[] for _ in range(m)]
        self.m, self.n = m, 0
        self.hash = hash
        self.compares = 0
        self.resizes = 0


def ct_find(t, key):
    """The count of key, or None."""
    # TODO 9.6: Hash the key to a bucket and look along its chain
    return None


def grow(t):
    # TODO 9.7: Make 2m empty chains and move every pair to the chain of its new bucket
    pass


def ct_add(t, key, by=1):
    """Adds by to the count of key (inserting it with count 0 if it is new); returns the new count."""
    # TODO 9.8: Find the pair of key in its chain, or put a new pair [key, by] at its front; grow if n > m
    return 0


def ct_chain_lengths(t, maxlen):
    hist = [0] * (maxlen + 1)
    for chain in t.bucket:
        hist[min(len(chain), maxlen)] += 1
    return hist, max(len(c) for c in t.bucket)
