"""app.py (Lab 5): a program that talks to the database through psycopg.

A program sends SQL to the server as text and gets rows back. Three things decide whether it is correct and fast:
how values get into the SQL (never by pasting text: parameters), how many round trips it makes (one statement for
a whole job, not one per row), and where its transactions begin and end.

    search_unsafe(conn, word)        products whose name contains word, built by pasting text (given: do not copy)
    search(conn, word)               the same, with a parameter
    make_copy_table(conn)            an empty table l05.ingredient_copy like food.ingredient (given)
    insert_each(conn, rows)          one INSERT and one COMMIT per row (given: the slow way)
    insert_many(conn, rows)          executemany in one transaction
    copy_rows(conn, rows)            COPY: the rows streamed to the server in one statement
    load_all_or_nothing(conn, rows)  all the rows in one transaction, or none of them
    brand_counts_n_plus_1(conn)      products per brand with one query per brand (given: the N + 1 problem)
    brand_counts(conn)               the same with one query
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
import psycopg  # noqa: E402


def search_unsafe(conn, word):
    """Given, and WRONG: the word is pasted into the text of the SQL. A word such as ' OR 1 = 1 -- changes the
    query itself (SQL injection), and an honest word with an apostrophe (Haldiram's) breaks it."""
    sql = "SELECT code, product_name FROM food.product WHERE product_name ILIKE '%" + word + "%' ORDER BY code"
    with conn.cursor() as cur:
        cur.execute(sql)
        return cur.fetchall()


def search(conn, word):
    """The (code, product_name) of the products whose name contains word, in any case, sorted by code. The word is
    sent as a parameter (%s in the SQL, the value in a separate list), so the server never reads it as SQL. The
    % signs of the pattern are part of the value: '%' + word + '%'."""
    # TODO 5.1: A query with a parameter
    raise NotImplementedError("TODO 5.1")


def make_copy_table(conn):
    """Given: l05.ingredient_copy, empty, with the columns of food.ingredient and the same primary key."""
    with conn.cursor() as cur:
        cur.execute("CREATE SCHEMA IF NOT EXISTS l05")
        cur.execute("DROP TABLE IF EXISTS l05.ingredient_copy")
        cur.execute("CREATE TABLE l05.ingredient_copy (code text, rank smallint, ingredient text NOT NULL, "
                    "percent float8 CHECK (percent >= 0), PRIMARY KEY (code, rank))")
    conn.commit()


def insert_each(conn, rows):
    """Given: the slow way. One INSERT and one COMMIT for each row: a round trip and a write to the log per row."""
    with conn.cursor() as cur:
        for r in rows:
            cur.execute("INSERT INTO l05.ingredient_copy VALUES (%s, %s, %s, %s)", r)
            conn.commit()


def insert_many(conn, rows):
    """Insert rows (tuples code, rank, ingredient, percent) into l05.ingredient_copy with one executemany and one
    commit at the end."""
    # TODO 5.2: Many rows, one transaction: executemany
    raise NotImplementedError("TODO 5.2")


def copy_rows(conn, rows):
    """The same with COPY ... FROM STDIN: open cur.copy("COPY l05.ingredient_copy FROM STDIN") as cp and write each
    row with cp.write_row(r); commit at the end."""
    # TODO 5.3: COPY: stream the rows in one statement
    raise NotImplementedError("TODO 5.3")


def load_all_or_nothing(conn, rows):
    """Insert all rows into l05.ingredient_copy in ONE transaction: if any row is refused, roll back, so that none
    of them stays, and return the error's SQLSTATE (a string); if all go in, commit and return None. Catch
    psycopg.Error only."""
    # TODO 5.4: All or nothing: one transaction, rolled back on an error
    raise NotImplementedError("TODO 5.4")


def brand_counts_n_plus_1(conn):
    """Given: the N + 1 problem. One query for the list of brands, then one more query for each brand."""
    with conn.cursor() as cur:
        cur.execute("SELECT brand_key, brand_name FROM food.brand ORDER BY brand_key")
        brands = cur.fetchall()
        out = []
        for key, name in brands:
            cur.execute("SELECT count(*) FROM food.product WHERE brand_key = %s", (key,))
            out.append((name, cur.fetchone()[0]))
    conn.rollback()
    return out


def brand_counts(conn):
    """The same list, (brand_name, products) in the order of brand_key, with ONE query: a join and a GROUP BY."""
    # TODO 5.5: One query instead of N + 1
    raise NotImplementedError("TODO 5.5")
