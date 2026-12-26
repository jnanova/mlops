"""conc.py (Lab 10): transactions on l10.stock(store_id, code, units), written as generators for sched.run: each
`yield` marks a point where the other session may take a step.

    sell_naive(conn, store, code, n)        read the units, then write units - n (given: it loses updates)
    sell_atomic(conn, store, code, n)       one UPDATE that subtracts
    sell_locking(conn, store, code, n)      SELECT ... FOR UPDATE, then UPDATE
    sell_snapshot(conn, store, code, n)     REPEATABLE READ: the second writer fails, and must retry
    with_retry(conn, make, tries)           runs a transaction again after a serialization failure
    take_if_enough(conn, level, store, code, n)   keeps the rule "both stores together hold at least 5 units"
    transfer_naive(conn, code, src, dst, n)       moves units between stores (given: can deadlock)
    transfer_ordered(conn, code, src, dst, n)     the same, locking the two rows in a fixed order
Each returns the new number of units (or None when there are not enough), unless its description says otherwise.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import psycopg  # noqa: E402

GET = "SELECT units FROM l10.stock WHERE store_id = %s AND code = %s"
SET = "UPDATE l10.stock SET units = %s WHERE store_id = %s AND code = %s"


def sell_naive(conn, store, code, n):
    """Given, and WRONG under concurrency: between the read and the write, another session may sell too."""
    with conn.cursor() as cur:
        cur.execute(GET, (store, code))
        units = cur.fetchone()[0]
        yield
        if units < n:
            conn.rollback()
            return None
        cur.execute(SET, (units - n, store, code))
    conn.commit()
    return units - n


def sell_atomic(conn, store, code, n):
    """One statement: UPDATE ... SET units = units - n WHERE store_id, code match AND units >= n, RETURNING units.
    Yield after it; then commit and return the units returned, or None if no row was updated."""
    # TODO 10.1: Cure 1: let the database do the arithmetic
    raise NotImplementedError("TODO 10.1")
    yield


def sell_locking(conn, store, code, n):
    """As sell_naive, but the read is SELECT ... FOR UPDATE: it locks the row until the transaction ends, so a second
    seller waits at its read. Keep the yield between the read and the write."""
    # TODO 10.2: Cure 2: lock the row when you read it
    raise NotImplementedError("TODO 10.2")
    yield


def sell_snapshot(conn, store, code, n):
    """As sell_naive, but the transaction starts with SET TRANSACTION ISOLATION LEVEL REPEATABLE READ. A second
    seller then fails at its UPDATE with SQLSTATE 40001 (psycopg.errors.SerializationFailure): let it propagate."""
    # TODO 10.3: Cure 3: a snapshot, and a failure instead of a wrong answer
    raise NotImplementedError("TODO 10.3")
    yield


def with_retry(conn, make, tries=5):
    """Run the transaction make() (a function returning a new generator) with `yield from`. If it raises
    psycopg.errors.SerializationFailure, roll back and run a new one, up to `tries` attempts in all (then let the
    error propagate). Return (its result, the number of attempts)."""
    # TODO 10.4: Retry after a serialization failure
    raise NotImplementedError("TODO 10.4")
    yield


def take_if_enough(conn, level, store, code, n):
    """The rule: the units of code in both stores together must stay at least 5. SET TRANSACTION ISOLATION LEVEL
    level; read the total of code over all stores; yield; if total - n >= 5, subtract n from this store's row, yield,
    commit and return True; otherwise roll back and return False."""
    # TODO 10.5: Write skew: a rule over two rows
    raise NotImplementedError("TODO 10.5")
    yield


def transfer_naive(conn, code, src, dst, n):
    """Given: moves n units of code from store src to store dst, locking src's row first. Two transfers in opposite
    directions can each hold one row and wait for the other: a deadlock."""
    with conn.cursor() as cur:
        cur.execute("UPDATE l10.stock SET units = units - %s WHERE store_id = %s AND code = %s", (n, src, code))
        yield
        cur.execute("UPDATE l10.stock SET units = units + %s WHERE store_id = %s AND code = %s", (n, dst, code))
        yield
    conn.commit()
    return True


def transfer_ordered(conn, code, src, dst, n):
    """The same transfer without deadlocks: first lock both rows with one SELECT ... FOR UPDATE that takes them in
    the order of store_id (ORDER BY store_id); yield; then the two UPDATEs; yield; commit; return True."""
    # TODO 10.6: No deadlock: take the locks in one fixed order
    raise NotImplementedError("TODO 10.6")
    yield
