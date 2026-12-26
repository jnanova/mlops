"""ops.py (Lab 9): sorting and joining tables that do not fit in memory, on a simulated disk that counts pages.

A table on the Disk is a list of pages, each a list of rows (tuples) holding at most disk.P rows. disk.read(name, i)
returns page i and counts one read; a Writer collects rows into pages and counts one write per page. An operator
may hold at most M pages in memory at a time. Keys are functions of a row, such as operator.itemgetter(0).

    make_runs(disk, t, key, M)          pass 0 of the sort: sorted runs of M pages each
    merge_pass(disk, runs, key, M)      one pass of (M - 1)-way merges
    external_sort(disk, t, key, M)      the whole sort (given)
    block_nested_loop(disk, R, S, rkey, skey, M)
    sort_merge_join(disk, R, S, rkey, skey, M)
    grace_hash_join(disk, R, S, rkey, skey, M)
Every join returns a list of rows r + s, for every pair with equal keys.
"""
import heapq
import itertools
import zlib


class Disk:
    """Given: the simulated disk."""

    def __init__(self, rows_per_page=40):
        self.P = rows_per_page
        self.tables = {}
        self.reads = self.writes = 0
        self._n = 0

    def store(self, name, rows):
        """Puts a table on the disk without counting (it was there already)."""
        rows = list(rows)
        self.tables[name] = [rows[i:i + self.P] for i in range(0, len(rows), self.P)]

    def pages(self, name):
        return len(self.tables[name])

    def read(self, name, i):
        self.reads += 1
        return list(self.tables[name][i])

    def new(self, prefix):
        self._n += 1
        name = "%s%d" % (prefix, self._n)
        self.tables[name] = []
        return name

    def drop(self, name):
        del self.tables[name]

    def rows(self, name):
        """Every row of a table, not counted (for checking)."""
        return [r for p in self.tables[name] for r in p]

    @property
    def io(self):
        return self.reads + self.writes


class Writer:
    """Given: writes rows to a new table, a page at a time: w = Writer(disk, "run"); w.add(row) ...; w.close().
    w.name is the table's name."""

    def __init__(self, disk, prefix):
        self.disk, self.name, self.buf = disk, disk.new(prefix), []

    def add(self, row):
        self.buf.append(row)
        if len(self.buf) == self.disk.P:
            self.flush()

    def flush(self):
        if self.buf:
            self.disk.writes += 1
            self.disk.tables[self.name].append(self.buf)
            self.buf = []

    def close(self):
        self.flush()
        return self.name


def scan(disk, name):
    """Given: the rows of a table, reading each page once, only when it is needed."""
    for i in range(disk.pages(name)):
        yield from disk.read(name, i)


def bucket(k, B):
    """Given: the partition of a key, from 0 to B - 1 (the same in every run of Python, unlike hash())."""
    return zlib.crc32(repr(k).encode()) % B


def make_runs(disk, t, key, M):
    """Pass 0: read the pages of table t, M at a time; sort the rows of each group by key in memory (a stable sort);
    write each group out as a run (a new table, with a Writer). Return the names of the runs, in order."""
    # TODO 9.1: Pass 0: sorted runs of M pages
    raise NotImplementedError("TODO 9.1")


def merge_pass(disk, runs, key, M):
    """One merge pass: take the runs in groups of M - 1 (one input page for each, one page for the output); merge
    each group into one new run with heapq.merge over scan() of its runs (ties go to the earlier run, which keeps
    the sort stable); drop the runs that were merged. Return the new runs, in order."""
    # TODO 9.2: A merge pass: (M - 1)-way merges
    raise NotImplementedError("TODO 9.2")


def external_sort(disk, t, key, M):
    """Given: the sorted table's name and the number of passes."""
    runs, passes = make_runs(disk, t, key, M), 1
    while len(runs) > 1:
        runs, passes = merge_pass(disk, runs, key, M), passes + 1
    return runs[0], passes


def block_nested_loop(disk, R, S, rkey, skey, M):
    """Read R in blocks of M - 2 pages (one page is left for S and one for the output). For each block, build a dict
    from key to the block's rows with that key, then read S page by page and join each row of S with the rows of
    the block that have its key. The output is returned, not written."""
    # TODO 9.3: Block nested loops
    raise NotImplementedError("TODO 9.3")


def sort_merge_join(disk, R, S, rkey, skey, M):
    """Sort R and S with external_sort; read both sorted tables once, side by side, in groups of equal keys
    (itertools.groupby over scan()); where the keys are equal, join every row of the R group with every row of the
    S group. Stop when either side runs out. Drop the two sorted tables at the end."""
    # TODO 9.4: Sort-merge join
    raise NotImplementedError("TODO 9.4")


def grace_hash_join(disk, R, S, rkey, skey, M):
    """Partition R, then S, into B = M - 1 tables (one Writer each) by bucket(key, B). Then, for each i, read
    partition i of R into a dict from key to rows (it must fit in M - 2 pages), read partition i of S and join each
    of its rows with the dict's rows of its key. Drop the partitions at the end."""
    # TODO 9.5: Grace hash join
    raise NotImplementedError("TODO 9.5")
