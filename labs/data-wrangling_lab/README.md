# Data Wrangling and Visualisation: the lab

One folder per session (`s01_reading` ... `s29_review`), and three shared folders:

| Folder | What it holds |
|:--|:--|
| `data/` | the raw data: an export of Open Food Facts, packaged foods sold in India (snapshot of 28 November 2026), a fixed sample of other countries' products, three taxonomies, `PROVENANCE.txt`, `LICENSE.txt` |
| `common/` | what every session uses: `labdata.py` (where the files are), `labplot.py` (the look of every chart), `labtest.py` and `figcheck.py` (the small test library), `check_release.py` |
| `release/` | made by your own programs: Session 4 writes Release 1 here (`make release` in `s04_release`), Session 8 adds Release 2 |

## Every session folder

    make test     run the tests of the session's programs
    make run      run the session's scripts (they print results and save charts in out/)
    make check    both
    make clean    remove out/ and Python's cache

Each program has steps marked `TODO`: read the step's description in the program, write it, and run `make test`
until its checks pass. The sessions from 25 on are Streamlit apps: `make app` starts one (open the address it
prints; Ctrl-C stops it).

## The data set you make, and who uses it

Sessions 1 to 4 turn the raw export into **Release 1**: one clean table of products (`release/products_r1.parquet`,
with a CSV copy and a data dictionary). Session 8 adds **Release 2**: ingredients, additives and labels as long
tables. "Clean" here means checked and documented, not preprocessed: no missing value is filled, nothing is
scaled or encoded, nothing is split. The course Machine Learning, in the same semester, uses this data
set for its whole lab, from its third lab session on, and does that modelling work itself.

    python3 common/check_release.py

checks your release against its contract and against the reference copy, and ends with `RELEASE 1 OK` (and
`RELEASE 2 OK`). If your release is not ready in time, ask your teacher for the reference copy and put it in
`release/`: the later sessions, and Machine Learning, need it.

## Setting up

The course workspace in GitHub Codespaces has everything that you need: Python with the libraries of `requirements.txt`. There is nothing to install.
