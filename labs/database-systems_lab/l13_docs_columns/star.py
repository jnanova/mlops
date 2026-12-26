"""star.py (Lab 13): the sales as a star schema in Parquet files, read by DuckDB; and how columns compress.

    export(conn, folder)          the fact table and three dimensions, from PostgreSQL to Parquet
    duck(folder)                  a DuckDB connection with views shop.sale, shop.store, shop.calendar and
                                  food.product over the Parquet files (given)
    run_sql(con, path)            runs the query of a .sql file on DuckDB; returns (rows, columns) (given)
    sizes(values, width)          the bytes of a column stored plain, with a dictionary, and as runs
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

TABLES = {
    "sale": "SELECT sale_id, day, store_id, code, qty, price_paise FROM shop.sale ORDER BY sale_id",
    "store": "SELECT store_id, city, state, kind FROM shop.store ORDER BY store_id",
    "calendar": "SELECT day, dow, month, is_weekend FROM shop.calendar ORDER BY day",
    "product": "SELECT code, product_name, brand_key, food_group, food_subgroup, nova_group FROM food.product "
               "ORDER BY code",
}


def export(conn, folder):
    """Write each query of TABLES to folder/NAME.parquet (zstd compression) and return {NAME: bytes of the file}.
    Run the query with a cursor, make a pyarrow table from the rows (pa.table, with a dict of columns named as in
    cur.description), and write it with pq.write_table(table, path, compression="zstd")."""
    # TODO 13.7: From PostgreSQL to Parquet
    raise NotImplementedError("TODO 13.7")


def duck(folder):
    """Given: a DuckDB connection in which the Parquet files appear under the names PostgreSQL uses."""
    import duckdb
    con = duckdb.connect()
    con.execute("CREATE SCHEMA shop; CREATE SCHEMA food")
    for name, schema in (("sale", "shop"), ("store", "shop"), ("calendar", "shop"), ("product", "food")):
        con.execute("CREATE VIEW %s.%s AS SELECT * FROM read_parquet('%s')"
                    % (schema, name, os.path.join(folder, name + ".parquet")))
    return con


def run_sql(con, path):
    """Given: the query of a .sql file (its comments removed) run on DuckDB: (rows as tuples, column names)."""
    text = open(path, encoding="utf-8").read()
    sql = "\n".join(l for l in text.split("\n") if not l.strip().startswith("--")).strip().rstrip(";")
    cur = con.execute(sql)
    return [tuple(r) for r in cur.fetchall()], [d[0] for d in cur.description]


def sizes(values, width):
    """The bytes needed for a column of values (a list), each value `width` bytes wide when stored plainly:
    plain: n * width;
    dictionary: the distinct values once (d * width) plus, for each value, its number in the dictionary in
        b = max(1, ceil(log2(d))) bits: d * width + ceil(n * b / 8);
    runs (run-length encoding): one (value, count) pair for each run of equal neighbours, a count taking 4 bytes:
        runs * (width + 4).
    Return {"plain": ..., "dictionary": ..., "runs": ...}."""
    # TODO 13.8: How a column compresses: dictionaries and runs
    raise NotImplementedError("TODO 13.8")
