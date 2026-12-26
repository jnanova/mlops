"""plans.py (Lab 9): what PostgreSQL did, read from EXPLAIN (ANALYZE, FORMAT JSON).

    explain(conn, sql, settings)   the top node of the plan, as a dict, after running the query (given)
    nodes(plan)                    every node of a plan, depth first (given)
    sort_report(conn, sql, work_mem)    how the Sort node sorted: in memory or on disk, and how much space it used
    hash_report(conn, sql, work_mem)    how many batches the Hash node used, and its peak memory
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))


def explain(conn, sql, settings=()):
    """Given: runs EXPLAIN (ANALYZE, FORMAT JSON) with SET LOCAL for each setting, and returns the top node."""
    with conn.cursor() as cur:
        for s in settings:
            cur.execute("SET LOCAL " + s)
        cur.execute("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql)
        out = cur.fetchone()[0][0]
    conn.rollback()
    out["Plan"]["Execution Time"] = out["Execution Time"]
    return out["Plan"]


def nodes(plan):
    """Given: the node and all the nodes below it, depth first."""
    out = [plan]
    for p in plan.get("Plans", []):
        out += nodes(p)
    return out


def sort_report(conn, sql, work_mem):
    """Run sql with SET LOCAL work_mem = 'work_mem' (for example '64kB'), parallel workers off
    (max_parallel_workers_per_gather = 0), and return (Sort Method, Sort Space Used, Sort Space Type) of the first
    Sort node: for example ("external merge", 21944, "Disk") or ("quicksort", 1953, "Memory")."""
    # TODO 9.6: How did PostgreSQL sort?
    raise NotImplementedError("TODO 9.6")


def hash_report(conn, sql, work_mem):
    """The same for the first Hash node (the build side of a hash join): (Hash Batches, Peak Memory Usage), the
    batches it really used and its peak memory in kB."""
    # TODO 9.7: How many batches did the hash join need?
    raise NotImplementedError("TODO 9.7")
