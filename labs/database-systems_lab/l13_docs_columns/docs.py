"""docs.py (Lab 13): helpers for the document half of the lab (given).

    build(conn)      runs docs.sql as far as it is written
    plan(conn, sql)  the node types of the plan of a query, depth first
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import labdb  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def build(conn):
    return labdb.script_until_todo(conn, os.path.join(HERE, "docs.sql"))


def plan(conn, sql):
    with conn.cursor() as cur:
        cur.execute("EXPLAIN (FORMAT JSON) " + sql)
        top = cur.fetchone()[0][0]["Plan"]
    conn.rollback()
    out = []

    def walk(n):
        out.append((n["Node Type"], n.get("Index Name")))
        for c in n.get("Plans", []):
            walk(c)
    walk(top)
    return out
