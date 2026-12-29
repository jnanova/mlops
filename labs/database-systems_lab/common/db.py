#!/usr/bin/env python3
"""db.py: your own PostgreSQL server for the lab, inside the lab folder.

Every student runs a private PostgreSQL 18 server whose files live in database-systems_lab/pgdata and which listens only on
a socket file in database-systems_lab/run: no network port, no administrator rights, and no clash with anyone else on the
same computer. The database is called food. Every make target of the lab starts the server when it is not
running, so after a restart of the computer nothing has to be done by hand.

    python3 db.py setup          Lab 1 (make db): make the server's files, start it, create the database food and
                                 load the release (schema release) from ../data, checking every file first
    python3 db.py start [NEED..] start the server if it is not running (making it first if needed), then make sure
                                 that each schema NEED is there: release, food (the course's schema, from Lab 2),
                                 shop (the made-up sales of real products, from Lab 7), vector (the extension
                                 pgvector, Lab 14)
    python3 db.py stop           stop the server (it also stops when the computer shuts down)
    python3 db.py status         is it running, where, and what is in the database
    python3 db.py psql [ARGS]    psql, connected to the database food (make psql, make sql)
    python3 db.py reset          stop the server, delete pgdata and run, and set up again from the data files

The schema food is the one you build in Lab 2. If a later lab finds it missing, or different from the one the
course expects (other tables, columns or row counts), it keeps yours under the name food_yours and restores the
course's own copy (food_reference.dump), so that no lab depends on another lab being finished.
"""
import getpass
import glob
import gzip
import hashlib
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
PGDATA = os.path.join(LAB, "pgdata")
RUN = os.path.join(LAB, "run")
LOG = os.path.join(RUN, "postgres.log")
DATA = os.path.join(LAB, "data")
DBNAME = "food"
REFERENCE_DUMP = os.path.join(HERE, "food_reference.dump")
PG_MAJOR = "18"


def short(path):
    """A path as the notes print it: the lab folder as ~/database-systems_lab."""
    return path.replace(LAB, "~/database-systems_lab")


def bindir():
    """The folder of the server programs (initdb, pg_ctl, pg_dump): PG_BIN if set, else that of PostgreSQL 18."""
    if os.environ.get("PG_BIN"):
        return os.environ["PG_BIN"]
    for d in ["/usr/lib/postgresql/%s/bin" % PG_MAJOR] + sorted(glob.glob("/usr/lib/postgresql/*/bin"), reverse=True):
        if os.path.exists(os.path.join(d, "initdb")):
            return d
    w = shutil.which("initdb")
    if w:
        return os.path.dirname(w)
    sys.exit("db.py: PostgreSQL's initdb was not found; install postgresql-18 or set PG_BIN")


def prog(name):
    return os.path.join(bindir(), name)


def quiet(cmd, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, **kw)


def running():
    if not os.path.exists(os.path.join(PGDATA, "PG_VERSION")):
        return False
    return quiet([prog("pg_ctl"), "status", "-D", PGDATA]).returncode == 0


SETTINGS = """
# --- settings of the Database Systems lab (db.py) ---
listen_addresses = ''                 # no network port: only the socket file below
unix_socket_directories = '%s'
unix_socket_permissions = 0700        # only your own account can connect, even on a shared computer
max_connections = 20
timezone = 'UTC'
log_timezone = 'UTC'
datestyle = 'iso, ymd'
jit = off                             # plans and times that do not depend on a just-in-time compiler
shared_buffers = 128MB
work_mem = 4MB
"""


def check_socket_path():
    """A socket file's path must be shorter than about 107 bytes (a limit of the operating system)."""
    if len(os.path.join(RUN, ".s.PGSQL.5432").encode()) > 103:
        sys.exit("db.py: the path of the lab folder is too long for the server's socket file (%s); move database-systems_lab "
                 "to a folder with a shorter path, for example your home folder" % RUN)


def make_run():
    check_socket_path()
    os.makedirs(RUN, mode=0o700, exist_ok=True)
    os.chmod(RUN, 0o700)
    if os.geteuid() == 0:                 # in Google Colab you are the administrator, and the server runs as the user student
        shutil.chown(RUN, getpass.getuser())


def init():
    make_run()
    r = quiet([prog("initdb"), "-D", PGDATA, "-U", getpass.getuser(), "-A", "trust", "--no-locale", "-E", "UTF8"])
    if r.returncode != 0:
        sys.exit("db.py: initdb failed:\n" + r.stdout)
    with open(os.path.join(PGDATA, "postgresql.conf"), "a") as f:
        f.write(SETTINGS % RUN)
    v = open(os.path.join(PGDATA, "PG_VERSION")).read().strip()
    print("initdb: the database cluster in %s (PostgreSQL %s)" % (short(PGDATA), v))


def start(verbose=False):
    if not os.path.exists(os.path.join(PGDATA, "PG_VERSION")):
        print("db.py: the lab's server is not made yet; making it now (this is what make db does in Lab 1)")
        setup()
        return
    if running():
        return
    make_run()
    r = quiet([prog("pg_ctl"), "-D", PGDATA, "-l", LOG, "-w", "start"])
    if r.returncode != 0:
        sys.exit("db.py: the server did not start; the end of its log, %s:\n%s" % (short(LOG), tail(LOG)))
    if verbose:
        print("server: started, listening on %s (no network port)" % short(RUN))


def tail(path, n=15):
    try:
        return "".join(open(path, errors="replace").readlines()[-n:])
    except OSError:
        return "(no log)"


def stop():
    if running():
        quiet([prog("pg_ctl"), "-D", PGDATA, "-m", "fast", "-w", "stop"])
        print("server: stopped")
    else:
        print("server: not running")


def connect(dbname=DBNAME, autocommit=False):
    import psycopg
    return psycopg.connect(host=RUN, dbname=dbname, user=getpass.getuser(), autocommit=autocommit)


# --------------------------------------------------------------------------------------------- the release
RELEASE_TABLES = [
    ("products", "products_r1.csv.gz", """
        code text, product_name text, brand text, brand_key text, quantity_value float8, quantity_unit text,
        serving_value float8, serving_unit text, food_group text, food_subgroup text, nova_group smallint,
        nutriscore_grade text, nutriscore_score smallint, energy_kcal float8, energy_source text,
        energy_mismatch boolean, fat float8, saturated_fat float8, trans_fat float8, carbohydrates float8,
        sugars float8, added_sugars float8, fibre float8, protein float8, salt float8, additives_n smallint,
        ingredients_text text, additives_tags text, labels_tags text, categories_tags text, barcode_valid boolean,
        possible_duplicate boolean, created timestamptz, last_modified timestamptz"""),
    ("ingredients", "ingredients_r2.csv.gz", "code text, rank smallint, ingredient text, percent float8"),
    ("additives", "additives_r2.csv.gz", "code text, tag text, e_number text, name text, additive_class text"),
    ("labels", "labels_r2.csv.gz", "code text, label text"),
    ("categories", "categories.csv.gz", "tag text, name text"),
    ("category_parents", "category_parents.csv.gz", "tag text, parent text"),
    ("rejected", "rejected_r1.csv.gz", """
        code text, product_name text, brand_key text, nova_group smallint, nutriscore_grade text, energy_kcal float8,
        fat float8, saturated_fat float8, trans_fat float8, carbohydrates float8, sugars float8, added_sugars float8,
        fibre float8, protein float8, salt float8"""),
    ("rejects", "rejects_r1.csv", "code text, rule text"),
]


def check_data():
    """Checks every file of ../data against SHA256SUMS; returns the number of files checked."""
    sums = os.path.join(DATA, "SHA256SUMS")
    bad, n = [], 0
    for line in open(sums):
        h, name = line.split()
        n += 1
        p = os.path.join(DATA, name)
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != h:
            bad.append(name)
    if bad:
        sys.exit("db.py: these data files are missing or changed: %s; get the file back with git restore" % ", ".join(bad))
    return n


def has_schema(cur, name):
    cur.execute("SELECT 1 FROM pg_namespace WHERE nspname = %s", (name,))
    return cur.fetchone() is not None


def load_release(conn):
    with conn.cursor() as cur:
        cur.execute("DROP SCHEMA IF EXISTS release CASCADE")
        cur.execute("CREATE SCHEMA release")
        cur.execute("COMMENT ON SCHEMA release IS 'The course data set as released: Open Food Facts, packaged foods "
                    "sold in India, snapshot of 28 November 2026 (ODbL; contents DbCL). Tables as given, no keys.'")
        for name, fname, cols in RELEASE_TABLES:
            cur.execute("CREATE TABLE release.%s (%s)" % (name, " ".join(cols.split())))
            path = os.path.join(DATA, fname)
            opener = gzip.open if fname.endswith(".gz") else open
            with opener(path, "rb") as f, cur.copy("COPY release.%s FROM STDIN WITH (FORMAT csv, HEADER true)"
                                                   % name) as cp:
                while True:
                    block = f.read(1 << 16)
                    if not block:
                        break
                    cp.write(block)
            cur.execute("ANALYZE release.%s" % name)
    conn.commit()


def vacuum(schema):
    """Bring the new tables to the state that the server gives them by itself a minute or two later: no empty pages at the end,
    every row known to be visible, and fresh statistics. So the sizes and the plans are the same from the first moment."""
    conn = connect(autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT quote_ident(schemaname) || '.' || quote_ident(tablename) FROM pg_tables WHERE schemaname = %s "
                    "ORDER BY tablename", (schema,))
        for (table,) in cur.fetchall():
            cur.execute("VACUUM (ANALYZE) " + table)
    conn.close()


def counts(conn, schema):
    with conn.cursor() as cur:
        cur.execute("SELECT c.relname FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = %s AND c.relkind = 'r' ORDER BY c.relname", (schema,))
        names = [r[0] for r in cur.fetchall()]
        out = []
        for t in names:
            cur.execute('SELECT count(*) FROM "%s"."%s"' % (schema, t))
            out.append((t, cur.fetchone()[0]))
    return out


def setup():
    if os.path.exists(os.path.join(PGDATA, "PG_VERSION")):
        print("initdb: the database cluster is already in %s" % short(PGDATA))
    else:
        init()
    start(verbose=True)
    n = check_data()
    c = connect("postgres", autocommit=True)
    with c.cursor() as cur:
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DBNAME,))
        if cur.fetchone() is None:
            cur.execute("CREATE DATABASE %s" % DBNAME)
    c.close()
    conn = connect()
    load_release(conn)
    vacuum("release")
    print("data: %d files of %s checked against SHA256SUMS" % (n, short(DATA)))
    print("database %s: schema release loaded" % DBNAME)
    for t, k in counts(conn, "release"):
        print("  release.%-18s %6d rows" % (t, k))
    conn.close()


# --------------------------------------------------------------------------------------------- the schema food
FOOD_TABLES = {"food_group": 11, "food_subgroup": 38, "brand": 2720, "product": 10600, "ingredient": 48013,
               "additive": 319, "product_additive": 17002, "product_label": 8927, "category": 1227,
               "category_parent": 1538, "product_category": 36748}


def food_fingerprint(conn, schema="food"):
    """{table: rows} of the tables of schema, or None if the schema is not there."""
    with conn.cursor() as cur:
        if not has_schema(cur, schema):
            return None
    return dict(counts(conn, schema))


def need_food(conn):
    fp = food_fingerprint(conn)
    if fp == FOOD_TABLES:
        return
    with conn.cursor() as cur:
        if fp is not None:
            cur.execute("DROP SCHEMA IF EXISTS food_yours CASCADE")
            cur.execute("ALTER SCHEMA food RENAME TO food_yours")
            why = "differs from the course's (tables and rows)"
        else:
            why = "is not there yet"
    conn.commit()
    if not os.path.exists(REFERENCE_DUMP):
        sys.exit("db.py: schema food %s, and common/food_reference.dump is missing" % why)
    r = quiet([prog("pg_restore"), "--no-owner", "-h", RUN, "-d", DBNAME, REFERENCE_DUMP])
    if r.returncode != 0:
        sys.exit("db.py: pg_restore of the course's schema food failed:\n" + r.stdout)
    vacuum("food")
    print("db.py: schema food %s; the course's copy was restored%s" % (
        why, " (yours is kept as food_yours)" if fp is not None else ""))


def need(names):
    conn = connect()
    with conn.cursor() as cur:
        if "release" in names and not has_schema(cur, "release"):
            conn.commit()
            load_release(conn)
            vacuum("release")
            print("db.py: schema release loaded")
    if "food" in names:
        need_food(conn)
    if "shop" in names:
        with conn.cursor() as cur:
            ok = has_schema(cur, "shop")
        if not ok:
            sys.path.insert(0, HERE)
            import make_sales
            make_sales.load(conn)
            vacuum("shop")
    if "vector" in names:
        with conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
        conn.commit()
    conn.close()


def status():
    if not running():
        print("server: not running (%s)" % ("made" if os.path.exists(PGDATA) else "not made yet"))
        return
    conn = connect()
    with conn.cursor() as cur:
        cur.execute("SELECT version()")
        print("server: running, %s" % cur.fetchone()[0].split(",")[0])
        print("files: %s; socket: %s" % (short(PGDATA), short(RUN)))
        cur.execute("SELECT nspname FROM pg_namespace WHERE nspname !~ '^(pg_|information_schema)' ORDER BY 1")
        schemas = [r[0] for r in cur.fetchall()]
    for s in schemas:
        rows = counts(conn, s)
        print("schema %-12s %2d tables, %8d rows" % (s, len(rows), sum(k for _, k in rows)))
    conn.close()


def psql(args):
    env = dict(os.environ, PGHOST=RUN, PGDATABASE=DBNAME, PGUSER=getpass.getuser())
    os.execvpe("psql", ["psql", "-X"] + args, env)


def reset():
    if running():
        stop()
    for d in (PGDATA, RUN):
        shutil.rmtree(d, ignore_errors=True)
    setup()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "setup":
        setup()
    elif cmd == "start":
        start()
        if len(sys.argv) > 2:
            need(sys.argv[2:])
    elif cmd == "stop":
        stop()
    elif cmd == "status":
        status()
    elif cmd == "psql":
        start()
        psql(sys.argv[2:])
    elif cmd == "reset":
        reset()
    else:
        sys.exit(__doc__)
