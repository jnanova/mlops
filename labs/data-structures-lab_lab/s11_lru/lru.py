"""lru.py: an LRU cache in Python (Session 11), as in lru.c: a dict maps each key to its node, and a doubly linked
list with a sentinel keeps the nodes in order of use, most recent first. (collections.OrderedDict and
functools.lru_cache are built the same way; bench_lru.py compares them.)"""


class LNode:
    def __init__(self, key):
        self.key = key
        self.prev = self.next = None


class Lru:
    """The fields of the cache: a record, used by the functions below."""

    def __init__(self, cap):
        self.cap = cap
        self.node = {}                     # key -> its node
        self.sent = LNode(None)
        self.sent.prev = self.sent.next = self.sent
        self.hits = self.misses = 0


def unlink(p):
    p.prev.next = p.next
    p.next.prev = p.prev


def push_front(c, p):
    # TODO 11.7: Insert p just after the sentinel: it becomes the most recently used
    pass


def lru_access(c, key):
    """One request: True for a hit, False for a miss (as lru_access in lru.c)."""
    # TODO 11.8: A hit moves the node to the front; a miss evicts the back node if the cache is full, then adds key
    return False


def lru_keys(c):
    out, p = [], c.sent.next
    while p is not c.sent:
        out.append(p.key)
        p = p.next
    return out
