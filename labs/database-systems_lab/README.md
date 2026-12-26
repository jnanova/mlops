# Database Systems: the lab

Fifteen lab sessions of two hours, one folder each. Every lab works on your own PostgreSQL server, which lives
inside this folder; the programs are Python (with psycopg) and files of SQL. Many labs build a part of a database
system by hand in Python (relational algebra, a slotted page, a buffer pool, a B+ tree, external sort and the join
algorithms, a lock manager, a write-ahead log, an index for vectors) and then compare it with what PostgreSQL does.

| Folder | Lab | What it does |
|:--|:-:|:--|
| `l01_algebra` | 1 | **your server** (`make db`); the release in psql; relational algebra in Python, checked against SQL |
| `l02_schema` | 2 | the schema `food`: tables, keys, foreign keys, CHECK constraints; filled from the release; the rejected products caught |
| `l03_queries` | 3 | SQL queries: joins, outer joins, grouping, NULLs and three-valued logic, subqueries, NOT IN against NOT EXISTS |
| `l04_windows` | 4 | window functions (top k per group, running totals, percentiles), views, recursive queries over the categories |
| `l05_programs` | 5 | programs: SQL injection and its cure, COPY against one row at a time, an all-or-nothing load, triggers, N+1 queries |
| `l06_design` | 6 | functional dependencies on the data; closure, keys, minimal cover; BCNF and 3NF; lossless joins |
| `l07_storage` | 7 | slotted pages in PostgreSQL's format, read byte by byte; a heap file; buffer pools with LRU, clock and MRU |
| `l08_index` | 8 | a B+ tree by hand; PostgreSQL's B-tree and BRIN; when an index scan beats a sequential scan |
| `l09_operators` | 9 | external merge sort, block nested loops, sort-merge and hash joins with pages counted; EXPLAIN ANALYZE |
| `l10_concurrency` | 10 | two sessions at once: lost updates and three cures, retries, write skew, deadlocks, row versions and VACUUM |
| `l11_schedules` | 11 | schedules on paper, checked by program: conflict serialisability, recoverability, strict 2PL and deadlocks |
| `l12_recovery` | 12 | a key-value store with a write-ahead log: crashes everywhere, redo and undo, checkpoints, the cost of fsync |
| `l13_docs_columns` | 13 | products as JSONB documents with a GIN index; the sales as a star schema in Parquet; DuckDB against PostgreSQL |
| `l14_vectors` | 14 | vector search: exact nearest neighbours, an IVF index by hand, pgvector's HNSW and IVFFlat, recall against time |
| `l15_pipeline` | 15 | a database in a machine-learning pipeline: features as a view, splits in SQL, snapshots, predictions, drift |

`common/` holds what every lab uses: `db.py` (your server: make it, start it, load the data, restore the course's
schema `food`), `labdb.py` (connecting from Python, running a file of SQL), `make_sales.py` (the made-up sales),
`labplot.py` (the look of the figures), `labtest.py` and `figcheck.py` (the small test library), and `lab.mk` (the
make rules of every lab).

## Your server

`make db`, in `l01_algebra` at the start of Lab 1, makes a PostgreSQL 18 server whose files live in `pgdata/` and
which listens only on a socket file in `run/`: no network port, no administrator rights, and no clash with anyone
else on the same computer. It creates the database `food` and loads the data set into the schema `release`, after
checking every data file against `data/SHA256SUMS`. Every `make` target starts the server when it is not running,
so after a restart of the computer nothing has to be done by hand. `make status` says what is in the database and
`make stop` stops the server; `python3 common/db.py reset` deletes the server's files and makes it again.

## The data

`data/` holds the course data set: packaged foods sold in India, from Open Food Facts (a frozen snapshot of 28
November 2026; ODbL, contents DbCL, see `data/LICENSE.txt` and `data/PROVENANCE.txt`). Release 1 is one checked
table of 10,600 products; Release 2 the ingredients, additives and labels as long tables; with them come the
categories of Open Food Facts that the products use (and their ancestors), and the 596 products the release
rejected, with the rule each one broke. `make db` loads them as they are into the schema `release`.

Lab 2 builds the schema `food` from them: 11 tables with keys and constraints. Every later lab that needs `food`
checks it first; if yours is missing or different (other tables or row counts), it is kept as `food_yours` and the
course's copy (`common/food_reference.dump`) is restored, so that no lab depends on another lab being finished.

From Lab 7 on, the schema `shop` holds **made-up** sales of the real products: 1,000,000 sales in 40 stores over
2025, drawn at random by `common/make_sales.py` (seed 402, the same for everyone). They are not real sales; they are
there so that a table is large enough for indexes, joins and column stores to matter.

## Every lab folder

    make test     run the tests of the lab's programs
    make run      run the lab's scripts (they print results and save figures in out/)
    make check    both
    make sql F=file.sql       run a file of SQL on your database
    make sql Q="SELECT ..."   run one statement
    make psql     an interactive psql on your database
    make clean    remove out/ and Python's cache

Each program (Python or SQL) has steps marked `TODO`: read the step's description, write it, and run `make test`
until its checks pass. The tests stop at the first step that is not written yet and name it. In a file of SQL a
step not yet written holds a stub (a statement that does nothing, or a query with no rows) so that the file still
runs.

## Setting up

PostgreSQL 18 with its contrib modules (`pageinspect`, `pgstattuple`) and the extension pgvector 0.8 or later
(Lab 14); on Ubuntu 24.04, add the PostgreSQL project's package repository (`sudo apt install postgresql-common`,
then `sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh`) and install `postgresql-18` and
`postgresql-18-pgvector`. Python 3.11 or later, and
the libraries of `requirements.txt` (`python3 -m pip install -r requirements.txt`): psycopg 3, pandas, NumPy,
PyArrow, DuckDB, scikit-learn and Matplotlib. Keep about 1 GB of disk free for the server: with the made-up sales
and the tables of the later labs it grows to about 700 MB.
