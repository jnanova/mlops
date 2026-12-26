"""bufpool.py (Lab 7): the buffer pool. A pool of n frames holds n pages in memory; access(page) returns True if
the page was there (a hit) or False if it had to be read (a miss), and on a miss with every frame full, a page is
evicted to make room. The policies differ only in which page they evict.

    LRU(n)     the least recently used page
    Clock(n)   the clock: an approximation of LRU with one reference bit per frame
    MRU(n)     the most recently used page
    run(pool, trace)          the number of hits of a pool on a list of page numbers (given)
    scan_trace, zipf_trace    traces of page numbers (given)
"""
from collections import OrderedDict

import numpy as np


class LRU:
    def __init__(self, n):
        self.n = n
        self.frames = OrderedDict()            # page -> None, the least recently used first

    def access(self, page):
        """A hit moves the page to the end (the most recently used). A miss with all n frames full evicts the first
        page; then the page is added at the end."""
        # TODO 7.7: LRU
        raise NotImplementedError("TODO 7.7")


class Clock:
    def __init__(self, n):
        self.n = n
        self.page = []                         # the page in each frame
        self.ref = []                          # its reference bit
        self.where = {}                        # page -> frame
        self.hand = 0

    def access(self, page):
        """A hit sets the frame's reference bit to 1. A miss: while there is an empty frame, use the next one.
        When all are full, look at the frame under the hand: if its bit is 1, set it to 0 and move the hand on;
        repeat until a frame with bit 0 is found; evict its page and put the new one there. The new page's bit is
        1, and the hand moves on one frame past it."""
        # TODO 7.8: Clock
        raise NotImplementedError("TODO 7.8")


class MRU(LRU):
    def access(self, page):
        """As LRU, but a miss with all frames full evicts the most recently used page (the last one)."""
        # TODO 7.9: MRU
        raise NotImplementedError("TODO 7.9")


def run(pool, trace):
    """Given: the number of hits."""
    return sum(pool.access(p) for p in trace)


def scan_trace(pages, times):
    """Given: a table of `pages` pages read from start to end, `times` times (a sequential scan, repeated)."""
    return list(range(pages)) * times


def zipf_trace(pages, n, s=1.0, seed=402):
    """Given: n page numbers from 0 to pages - 1; page k is chosen with a probability proportional to 1 / (k + 1)^s,
    as index lookups for popular products would touch a few pages often and most pages rarely."""
    rng = np.random.default_rng(seed)
    w = 1.0 / np.arange(1, pages + 1) ** s
    hot = rng.permutation(pages)                 # the popular pages are spread over the table
    return [int(hot[k]) for k in rng.choice(pages, size=n, p=w / w.sum())]
