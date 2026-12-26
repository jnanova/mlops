"""wal.py (Lab 12): a key-value store that survives crashes, with a write-ahead log.

What survives a crash is the Disk: disk.log (the log records flushed so far, in order) and disk.data with
disk.data_lsn (the value of each key on disk, and the LSN of the last update that the disk copy includes). The
Store keeps everything else in memory: the values (cache), the LSN of the last update of each key (lsn_of), the
log records not yet flushed (buf), and the updates of each active transaction (active). A crash loses the Store.

Log records are dicts: {"lsn", "type", "t"} with type BEGIN, UPDATE, CLR, COMMIT, ABORT or CHECKPOINT; an UPDATE
and a CLR (a compensation record, written while undoing) also have "k", "old" and "new" (None: no value), and a
CHECKPOINT has "active", the list of transactions active at that moment.

The policy is STEAL (a dirty value may be written to disk before its transaction commits: undo is needed) and NO
FORCE (a commit writes only the log, not the values: redo is needed). The rule of the write-ahead log: no value
reaches the disk before the log records of its updates do.
"""


class Disk:
    """Given: what survives."""

    def __init__(self):
        self.log, self.data, self.data_lsn = [], {}, {}


class Store:
    def __init__(self, disk):
        """Given: a store over a disk (after recovery, recover() makes it)."""
        self.disk = disk
        self.cache = dict(disk.data)
        self.lsn_of = dict(disk.data_lsn)
        self.buf = []
        self.active = {}                      # t -> the LSNs of its UPDATE records, in order
        self.next_lsn = (disk.log[-1]["lsn"] + 1) if disk.log else 1

    def append(self, rec):
        """Given: gives rec the next LSN and adds it to the log buffer (in memory). Returns the LSN."""
        rec["lsn"] = self.next_lsn
        self.next_lsn += 1
        self.buf.append(rec)
        return rec["lsn"]

    def flush_log(self, upto=None):
        """Given: moves the buffered records with LSN <= upto (all of them if upto is None) to disk.log."""
        keep = []
        for r in self.buf:
            (self.disk.log if upto is None or r["lsn"] <= upto else keep).append(r)
        self.buf = keep

    def record(self, rec):
        """Given: the record of an LSN, from the buffer or the disk."""
        for r in self.buf + self.disk.log[::-1]:
            if r["lsn"] == rec:
                return r
        raise KeyError(rec)

    def get(self, k):
        return self.cache.get(k)

    def _set(self, k, v, lsn):
        """Given: puts v (None: removes k) into the cache, and remembers lsn as the key's last update."""
        if v is None:
            self.cache.pop(k, None)
        else:
            self.cache[k] = v
        self.lsn_of[k] = lsn

    def begin(self, t):
        """Given."""
        self.append({"type": "BEGIN", "t": t})
        self.active[t] = []

    def dirty(self):
        """Given: the keys whose value in memory includes updates that the disk copy does not."""
        return sorted(k for k in self.lsn_of if self.lsn_of[k] > self.disk.data_lsn.get(k, 0))

    def update(self, t, k, v):
        """Transaction t sets k to v (None removes it). Log first: an UPDATE record with the old value (the value
        now, or None) and the new one; then change the cache with _set and the record's LSN; note the LSN in
        active[t]."""
        # TODO 12.1: An update: the log record first, with the old and the new value
        raise NotImplementedError("TODO 12.1")

    def commit(self, t, flush=True):
        """Append a COMMIT record; with flush (the normal case) flush the whole log before returning, so that a
        commit that has returned survives any crash. Then t is no longer active."""
        # TODO 12.2: Commit: the log reaches the disk before commit returns
        raise NotImplementedError("TODO 12.2")

    def abort(self, t):
        """Undo t's updates, the last first: for each, append a CLR record that sets k back to the UPDATE's old
        value (its own old is the value now), and apply it with _set. Then append ABORT; t is no longer active.
        (The log need not be flushed: if the abort is lost in a crash, recovery undoes t again.)"""
        # TODO 12.3: Abort: undo, and log the undo (compensation records)
        raise NotImplementedError("TODO 12.3")

    def flush_item(self, k):
        """The buffer manager writes k's value to disk (even if its transaction has not committed: STEAL). The rule
        of the write-ahead log comes first: flush the log up to lsn_of[k]. Then copy the value (or its absence)
        and lsn_of[k] to disk.data and disk.data_lsn."""
        # TODO 12.4: Writing a value to disk: the WAL rule
        raise NotImplementedError("TODO 12.4")

    def checkpoint(self):
        """A sharp checkpoint: flush every dirty key (with flush_item), then append a CHECKPOINT record listing the
        active transactions (sorted) and flush the log. After it, recovery need not redo anything older."""
        # TODO 12.5: A checkpoint
        raise NotImplementedError("TODO 12.5")


def recover(disk):
    """Recovery after a crash. Returns (a new Store, a report {"scanned", "redone", "undone", "losers"}).
    Analysis: find the last CHECKPOINT; redo starts just after it (at the start of the log if there is none). The
    losers are the transactions that were active at the checkpoint or began after it, and did not COMMIT or ABORT
    after it (sorted).
    Redo (repeat history): from the start point on, for each UPDATE and CLR whose LSN is above disk.data_lsn of its
    key, set the value in the new store's cache with _set; count them in "redone", and all the records from the
    start point on in "scanned".
    Undo: make each loser active again with the LSNs of its UPDATE records in the whole log, then store.abort(it);
    count its UPDATE records in "undone". Finally flush the log."""
    # TODO 12.6: Recovery: analysis, redo, undo
    raise NotImplementedError("TODO 12.6")


def workload(rng, n_txn=12, keys="abcdefgh", p_abort=0.2, p_flush=0.3, p_checkpoint=0.05, overlap=3):
    """Given: a list of events for a Store, with up to `overlap` transactions active at once; a transaction locks the
    keys it writes until it ends (strict two-phase locking), so no two active transactions write the same key.
    Events: ("begin", t), ("put", t, k, v), ("commit", t), ("abort", t), ("flush", k), ("checkpoint",)."""
    ev, active, locks, started, t_next = [], {}, {}, 0, 1
    while started < n_txn or active:
        if active and (started == n_txn or len(active) == overlap or rng.random() < 0.5):
            t = rng.choice(sorted(active))
            free = [k for k in keys if locks.get(k, t) == t]
            if active[t] >= 3 or not free or rng.random() < 0.25:
                ev.append(("abort" if rng.random() < p_abort else "commit", t))
                for k in [k for k, u in locks.items() if u == t]:
                    del locks[k]
                del active[t]
            else:
                k = rng.choice(free)
                locks[k] = t
                active[t] += 1
                ev.append(("put", t, k, "%s%d" % (k, len(ev))))
        else:
            ev.append(("begin", t_next))
            active[t_next] = 0
            t_next += 1
            started += 1
        r = rng.random()
        if r < p_flush:
            ev.append(("flush", rng.choice(keys)))
        elif r < p_flush + p_checkpoint:
            ev.append(("checkpoint",))
    return ev


def play(store, events):
    """Given: runs events on a store (a flush of a key that is not dirty does nothing)."""
    for e in events:
        if e[0] == "begin":
            store.begin(e[1])
        elif e[0] == "put":
            store.update(e[1], e[2], e[3])
        elif e[0] == "commit":
            store.commit(e[1])
        elif e[0] == "abort":
            store.abort(e[1])
        elif e[0] == "flush":
            if e[1] in store.dirty():
                store.flush_item(e[1])
        else:
            store.checkpoint()
