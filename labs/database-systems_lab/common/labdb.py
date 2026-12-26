"""labdb.py: the lab's connection to your database, and the running of SQL files that hold steps.

    conn = labdb.connect()                     a connection to your database food (a transaction is open until
                                               you commit; labdb.connect(autocommit=True) for none)
    labdb.done(path, "3.1")                    raises NotImplementedError("TODO 3.1") if the file still holds the
                                               line "-- TODO 3.1", so that a test stops at the first step not written
    labdb.todos(path)                          the ids of the steps of a file still marked TODO
    labdb.script(conn, path)                   runs a file of SQL statements and commits
    labdb.script_until_todo(conn, path)        runs the part of a file before its first TODO line and commits;
                                               returns that TODO's step id (None if the file has none)
    rows, cols = labdb.query_file(conn, path)  runs a file that holds one query: its rows and the names of its columns
    labdb.rows(conn, sql, params)              the rows of a query
    labdb.scalar(conn, sql, params)            the single value of a query
    labdb.df(conn, sql, params)                the result of a query as a pandas DataFrame
    labdb.sqlstate(conn, sql, params)          runs a statement inside a savepoint and returns the SQLSTATE of its
                                               error and the constraint named (None, None if it succeeds); the
                                               transaction goes on either way
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import db  # noqa: E402

TODO = re.compile(r"^\s*--\s*TODO\s+(\S+):", re.M)


def connect(autocommit=False):
    return db.connect(autocommit=autocommit)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def todos(path):
    return TODO.findall(read(path))


def done(path, step):
    if step in todos(path):
        raise NotImplementedError("TODO %s" % step)


def script(conn, path):
    sql = read(path)
    with conn.cursor() as cur:
        cur.execute(sql)
        cur.execute("RESET search_path")          # a script's SET search_path must not change later queries
    conn.commit()


def script_until_todo(conn, path):
    sql = read(path)
    m = TODO.search(sql)
    part = sql[:m.start()] if m else sql
    with conn.cursor() as cur:
        cur.execute(part)
        cur.execute("RESET search_path")
    conn.commit()
    return m.group(1) if m else None


def query_file(conn, path, step=None):
    """The rows and column names of the one query in path; with step, first checks that the step is written."""
    if step:
        done(path, step)
    sql = read(path).strip().rstrip(";")
    with conn.cursor() as cur:
        cur.execute(sql)
        cols = [d.name for d in cur.description]
        rows = cur.fetchall()
    conn.rollback()
    return rows, cols


def rows(conn, sql, params=None):
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def scalar(conn, sql, params=None):
    r = rows(conn, sql, params)
    return r[0][0] if r else None


def df(conn, sql, params=None):
    import pandas as pd
    with conn.cursor() as cur:
        cur.execute(sql, params)
        cols = [d.name for d in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=cols)


def sqlstate(conn, sql, params=None):
    import psycopg
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(sql, params)
        return None, None
    except psycopg.Error as e:
        return e.sqlstate, getattr(e.diag, "constraint_name", None)
