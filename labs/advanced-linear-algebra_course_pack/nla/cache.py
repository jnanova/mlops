"""A small simulator of a cache, to count memory traffic exactly (Lecture 8).

The cache holds `lines` cache lines of `width` numbers each. When a number is needed that is not in the cache, the whole
line that holds it is brought from memory (one miss) and the line used longest ago is thrown out."""
from collections import OrderedDict


class Cache:
    def __init__(self, lines, width):
        self.lines, self.width = lines, width
        self.store = OrderedDict()
        self.hits = self.misses = 0

    def touch(self, address):
        line = address // self.width
        if line in self.store:
            self.hits += 1
            self.store.move_to_end(line)
        else:
            self.misses += 1
            self.store[line] = True
            if len(self.store) > self.lines:
                self.store.popitem(last=False)


def matmul_misses(n, order="ijk", block=None, lines=32, width=8):
    """Misses of C = C + A B for n x n matrices stored by rows, with the loops in the given order.

    With block=b the matrices are cut into b x b tiles and the tiles are multiplied one pair at a time."""
    cache = Cache(lines, width)
    A, B, C = 0, n * n, 2 * n * n                 # the first address of each matrix
    b = block or n
    for i0 in range(0, n, b):
        for j0 in range(0, n, b):
            for k0 in range(0, n, b):
                rng = {"i": range(i0, min(i0 + b, n)), "j": range(j0, min(j0 + b, n)), "k": range(k0, min(k0 + b, n))}
                idx = {}
                for idx[order[0]] in rng[order[0]]:
                    for idx[order[1]] in rng[order[1]]:
                        for idx[order[2]] in rng[order[2]]:
                            i, j, k = idx["i"], idx["j"], idx["k"]
                            cache.touch(A + i * n + k)
                            cache.touch(B + k * n + j)
                            cache.touch(C + i * n + j)
    return cache.misses
