"""page.py (Lab 7): a slotted page in the format of PostgreSQL, and a heap file made of such pages.

A page is 8192 bytes. It starts with a 24-byte header; then come the line pointers, 4 bytes each, one per slot,
growing towards the end; the records are stored from the end of the page, growing towards the start. The free
space is the gap between them: from pd_lower (the end of the line pointers) to pd_upper (the start of the records).

    header   bytes 12-13 pd_lower, 14-15 pd_upper, 16-17 pd_special, 18-19 the page size and version (all
             little-endian unsigned 16-bit numbers); the other bytes are left 0 here
    a line pointer, one 32-bit little-endian word: bits 0-14 lp_off (where the record starts), bits 15-16 lp_flags
             (0 unused, 1 normal, 3 dead), bits 17-31 lp_len (its length in bytes)
    records  each starts at a multiple of 8 (MAXALIGN), as in PostgreSQL

Slots are numbered from 1, pages from 0: (page, slot) is what PostgreSQL calls the ctid of a row.
"""
import struct

PAGE = 8192
HEADER = 24
LP = 4
UNUSED, NORMAL, DEAD = 0, 1, 3


def align(n):
    """Given: n rounded up to a multiple of 8."""
    return (n + 7) & ~7


def lp_unpack(word):
    """The (lp_off, lp_flags, lp_len) packed in one 32-bit word: bits 0-14, 15-16 and 17-31."""
    # TODO 7.1: The line pointer: three numbers in 32 bits
    raise NotImplementedError("TODO 7.1")


def lp_pack(off, flags, length):
    """The 32-bit word that holds off (15 bits), flags (2 bits) and length (15 bits)."""
    # TODO 7.2: And back
    raise NotImplementedError("TODO 7.2")


class Page:
    """Given: the header and the line pointers. Page() is a new, empty page; Page(raw) wraps 8192 bytes, such as a
    page of PostgreSQL read by get_raw_page."""

    def __init__(self, raw=None):
        if raw is None:
            self.b = bytearray(PAGE)
            struct.pack_into("<HHHH", self.b, 12, HEADER, PAGE, PAGE, PAGE | 4)
        else:
            assert len(raw) == PAGE
            self.b = bytearray(raw)

    lower = property(lambda self: struct.unpack_from("<H", self.b, 12)[0],
                     lambda self, v: struct.pack_into("<H", self.b, 12, v))
    upper = property(lambda self: struct.unpack_from("<H", self.b, 14)[0],
                     lambda self, v: struct.pack_into("<H", self.b, 14, v))

    def nslots(self):
        return (self.lower - HEADER) // LP

    def free(self):
        return self.upper - self.lower

    def lp(self, slot):
        """(off, flags, length) of a slot, numbered from 1."""
        return lp_unpack(struct.unpack_from("<I", self.b, HEADER + LP * (slot - 1))[0])

    def set_lp(self, slot, off, flags, length):
        struct.pack_into("<I", self.b, HEADER + LP * (slot - 1), lp_pack(off, flags, length))

    def items(self):
        """[(slot, off, flags, length)] for every slot."""
        return [(s,) + self.lp(s) for s in range(1, self.nslots() + 1)]

    def insert(self, rec):
        """Store the bytes rec and return its slot number, or None if the page has no room. A record needs
        align(len(rec)) bytes plus 4 for a line pointer (as in PostgreSQL's heap, the 4 are needed even when a
        slot is reused). Use the first UNUSED slot if there is one, else add a slot: pd_lower grows by 4. The
        record goes just below pd_upper, at an offset that is a multiple of 8, and pd_upper moves down to it."""
        # TODO 7.3: Insert a record into the page
        raise NotImplementedError("TODO 7.3")

    def get(self, slot):
        """The bytes of the record in slot, or None if the slot is not NORMAL (or does not exist)."""
        # TODO 7.4: Read a record; delete one
        raise NotImplementedError("TODO 7.4")

    def compact(self):
        """Move the NORMAL records together at the end of the page, the one with the highest offset first, so that
        they keep their order on the page; update their line pointers (their slot numbers do not change); make
        every DEAD slot UNUSED (0, 0, 0); set pd_upper. Return the number of bytes of free space gained."""
        # TODO 7.5: Compact the page: what VACUUM does to a page
        raise NotImplementedError("TODO 7.5")


class HeapFile:
    """A table stored as a list of pages, filled one after the other."""

    def __init__(self):
        self.pages = []

    def insert(self, rec):
        """Insert rec into the last page; if it does not fit (or there is no page yet), add a new page and insert
        it there. Return its (page, slot); pages are numbered from 0. A record too large for an empty page:
        ValueError."""
        # TODO 7.6: A heap file: the last page, or a new one
        raise NotImplementedError("TODO 7.6")

    def fetch(self, rid):
        """Given: the record with the ctid rid = (page, slot)."""
        page, slot = rid
        return self.pages[page].get(slot)

    def scan(self):
        """Given: every (rid, record), page by page and slot by slot."""
        for p, page in enumerate(self.pages):
            for s, off, fl, n in page.items():
                if fl == NORMAL:
                    yield (p, s), page.get(s)
