"""index.py (Lab 8): what the planner does with the indexes of l08.sale.

    prepare(conn)              runs indexes.sql (as far as it is written) and VACUUM ANALYZE l08.sale (given)
    plan_nodes(conn, sql)      the nodes of the plan of a query, from EXPLAIN (FORMAT JSON)
    timed(conn, sql, settings) the execution time of a query, in milliseconds, with planner settings (given)
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def prepare(conn):
    """Given: indexes.sql up to its first TODO; then VACUUM ANALYZE, which cannot run inside a transaction (it also
    sets the visibility map that index-only scans need). Returns the TODO met, or None."""
    todo = labdb.script_until_todo(conn, os.path.join(HERE, "indexes.sql"))
    conn.autocommit = True
    conn.execute("VACUUM ANALYZE l08.sale")
    conn.autocommit = False
    return todo


def plan_nodes(conn, sql):
    """The nodes of the plan of sql, depth first from the top: a list of (node type, index name or None), e.g.
    [("Aggregate", None), ("Index Only Scan", "sale_store_day")]. EXPLAIN (FORMAT JSON) returns one row with one
    value: a list holding one dict, whose "Plan" is the top node; a node's children are in its "Plans" list (if
    any), and a scan by an index has an "Index Name". (psycopg turns the JSON into Python lists and dicts.)"""
    # TODO 8.6: Read the plan: EXPLAIN (FORMAT JSON)
    raise NotImplementedError("TODO 8.6")


def timed(conn, sql, settings=(), repeat=3):
    """Given: the best of `repeat` execution times (ms) reported by EXPLAIN ANALYZE, with SET LOCAL for each
    setting, e.g. ("enable_seqscan = off",). TIMING OFF leaves out the cost of timing each row."""
    best = None
    for _ in range(repeat):
        with conn.cursor() as cur:
            for s in settings:
                cur.execute("SET LOCAL " + s)
            cur.execute("EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + sql)
            t = cur.fetchone()[0][0]["Execution Time"]
        conn.rollback()
        best = t if best is None else min(best, t)
    return best


if __name__ == "__main__":
    c = labdb.connect()
    print(json.dumps(plan_nodes(c, sys.argv[1])))
