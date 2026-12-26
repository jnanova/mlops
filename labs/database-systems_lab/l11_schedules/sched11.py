"""sched11.py (Lab 11): schedules of transactions, as in the lectures.

A schedule is a list of operations (t, a, x): transaction t (an int), action a ('R' read, 'W' write, 'C' commit,
'A' abort), item x (a str, or None for C and A). parse("R1(A) W2(A) C1 C2") makes one; fmt(s) writes it back.

    conflicts(s)                 the pairs of positions (i, j), i < j, whose operations conflict
    precedence(s)                the edges Ti -> Tj of the precedence graph
    serial_order(s)              a serial order equivalent by conflicts, or None if there is a cycle
    reads_from(s)                who read what from whom
    classify(s)                  recoverable? cascadeless? strict?
    grant(locks, t, mode, x)     the lock table of strict two-phase locking
    find_cycle(waits)            a cycle in the wait-for graph
    strict_2pl(requests)         runs the requests under strict 2PL (given), using grant and find_cycle
"""
import re

OP = re.compile(r"([RWCA])(\d+)(?:\((\w+)\))?")


def parse(text):
    """Given: 'R1(A) W2(B) C1' -> [(1, 'R', 'A'), (2, 'W', 'B'), (1, 'C', None)]."""
    return [(int(t), a, x) for a, t, x in OP.findall(text)]


def fmt(s):
    """Given."""
    return " ".join("%s%d(%s)" % (a, t, x) if x else "%s%d" % (a, t) for t, a, x in s)


def committed(s):
    """Given: the transactions that commit in s."""
    return {t for t, a, x in s if a == "C"}


def conflicts(s):
    """The pairs (i, j) of positions with i < j whose operations conflict: both reads or writes, of the same item,
    by different transactions, at least one a write, both transactions committed in s. In order of (i, j)."""
    # TODO 11.1: Conflicting pairs
    raise NotImplementedError("TODO 11.1")


def precedence(s):
    """The precedence graph: the set of edges (Ti, Tj), one for each conflicting pair whose first operation is Ti's."""
    # TODO 11.2: The precedence graph
    raise NotImplementedError("TODO 11.2")


def serial_order(s):
    """The committed transactions in a serial order with the same conflicts (a topological order of the precedence
    graph; when several transactions are free, take the smallest number first), or None if the graph has a
    cycle (the schedule is not conflict serialisable)."""
    # TODO 11.3: Conflict serialisable? A topological sort
    raise NotImplementedError("TODO 11.3")


def reads_from(s):
    """For each read R_j(x) at position k: if the last write of x before k by a transaction other than j (that has
    not aborted before k) is W_i(x), record (k, j, i, x). A read of j's own write, or of the initial value, is not
    recorded. In order of k."""
    # TODO 11.4: Who reads from whom
    raise NotImplementedError("TODO 11.4")


def classify(s):
    """{'recoverable': ..., 'cascadeless': ..., 'strict': ...} for s.
    Recoverable: whenever j reads from i and j commits, i commits before j does.
    Cascadeless: whenever j reads from i, i has committed before the read.
    Strict: no transaction reads or writes an item that another has written, until that writer commits or aborts."""
    # TODO 11.5: Recoverable, cascadeless, strict
    raise NotImplementedError("TODO 11.5")


def grant(locks, t, mode, x):
    """The lock table: locks[x] = (mode, set of holders), mode 'S' (shared) or 'X' (exclusive). Grant transaction t
    a lock of mode on x if it can have it, record it in locks and return True; otherwise change nothing and return
    False. A free item: granted. t already holds X, or holds S and asks for S: granted. S held by others, S asked:
    granted (t joins the holders). S held by t alone, X asked: upgraded to X. Anything else: refused."""
    # TODO 11.6: The lock table
    raise NotImplementedError("TODO 11.6")


def find_cycle(waits):
    """waits maps each transaction to the set of transactions it waits for. Return a cycle as a list of
    transactions [t1, t2, ..., tk] with t1 -> t2 -> ... -> tk -> t1, or None. Search from the smallest transaction
    first and follow the smallest successor first (a depth-first search), so the answer is always the same."""
    # TODO 11.7: A cycle in the wait-for graph
    raise NotImplementedError("TODO 11.7")


def strict_2pl(requests):
    """Given: runs the operations of requests (each transaction's operations in its order, the transactions
    interleaved as they arrive) under strict two-phase locking. A read needs S, a write X; locks are released at
    commit or abort. A transaction whose request is refused waits, and its later operations wait behind it; after
    every step the waiting requests are tried again, oldest first. A cycle in the wait-for graph is a deadlock:
    the youngest transaction in it (the largest number) is aborted. Returns (schedule run, aborted, log)."""
    locks, queue, out, aborted, log = {}, list(requests), [], [], []
    blocked = {}                                    # t -> (operation, the transactions it waits for)

    def release(t):
        for x in list(locks):
            mode, who = locks[x]
            who.discard(t)
            if not who:
                del locks[x]

    while queue:
        progress = False
        for k, (t, a, x) in enumerate(queue):
            if t in aborted:
                queue.pop(k)
                progress = True
                break
            if any(u == t for u, _, _ in queue[:k]):
                continue                            # an earlier operation of t is still waiting
            if a in "RW" and not grant(locks, t, "S" if a == "R" else "X", x):
                blocked[t] = ((t, a, x), set(locks[x][1]) - {t})
                continue
            blocked.pop(t, None)
            out.append(queue.pop(k))
            if a in "CA":
                release(t)
            progress = True
            break
        if progress:
            continue
        cycle = find_cycle({t: w for t, (_, w) in blocked.items()})
        if cycle is None:
            raise RuntimeError("no progress and no deadlock")
        victim = max(cycle)
        log.append("deadlock %s: T%d aborted" % (" -> ".join("T%d" % c for c in cycle + cycle[:1]), victim))
        aborted.append(victim)
        blocked.pop(victim)
        out.append((victim, "A", None))
        release(victim)
    return out, aborted, log
