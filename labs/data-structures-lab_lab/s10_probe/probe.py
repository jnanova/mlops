"""probe.py: open addressing with linear probing and tombstones, in Python (Session 10), as in probe.c. A slot is
None (empty), TOMB (a deleted key used to be here) or a [key, count] pair."""

MASK = (1 << 64) - 1
TOMB = object()                     # a unique object: no key can be equal to it


def fnv1a(s):
    h = 14695981039346656037
    for b in s.encode():
        h = ((h ^ b) * 1099511628211) & MASK
    return h


def home_slot(h, m):
    """The first slot to probe: the high half of h folded into the low half, then the low bits (as in probe.c)."""
    return (h ^ (h >> 32)) & (m - 1)


class ProbeTab:
    """The fields of the table of probe.h: a record, used by the functions below."""

    def __init__(self, m=8, max_load=0.5):
        self.slot = [None] * m      # m is a power of 2
        self.m, self.n, self.used = m, 0, 0
        self.max_load = max_load    # 0: never resize
        self.probes = 0
        self.resizes = 0


def locate(t, key):
    """The index of the slot of key, or None."""
    # TODO 10.5: Probe from the home slot one slot at a time; stop at an empty slot; skip tombstones
    return None


def pt_find(t, key):
    i = locate(t, key)
    return None if i is None else t.slot[i][1]


def resize(t, newm):
    # TODO 10.6: Make newm empty slots and re-insert every live pair at its first empty slot
    pass


def pt_add(t, key, by=1):
    i = locate(t, key)
    if i is None:
        if t.max_load > 0 and t.used + 1 > t.max_load * t.m:
            resize(t, 2 * t.m)
        # TODO 10.7: Probe to the first slot that is empty or a tombstone; put a new pair [key, 0] there
        raise NotImplementedError("TODO 10.7")
    t.slot[i][1] += by
    return t.slot[i][1]


def pt_delete(t, key):
    # TODO 10.8: Find the key and leave a tombstone in its slot
    return False


def pt_rehash(t):
    """Rebuilds the table at the same size: the tombstones are dropped."""
    resize(t, t.m)
