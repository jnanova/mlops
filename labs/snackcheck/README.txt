Course pack: Software Engineering
===========================================

snackcheck decides which packaged snacks and drinks a school canteen may sell. It is the
course case: every lecture works on some part of it, and every program in the notes runs
on it. It is small on purpose: about 700 lines of code, 80 tests and a few tools.

  src/snackcheck/   the package
      model.py        products, nutrients and kinds; parsing a row safely (L16, L24)
      thresholds.py   low, medium and high levels of a nutrient (L15, L29)
      policy.py       the canteen policy, versions 1 and 2, and decide() (L10, L16, L41)
      catalogue.py    the Repository pattern: CSV and in-memory catalogues (L18)
      kind_model.py   the machine learning component: is it a drink? (L6, L20, L34)
      review.py       review requests: a state machine (L10, L14, L30, L36)
      notify.py       the Observer pattern (L17)
      retry.py        retries with exponential backoff and jitter (L24, L42)
      report.py, cli.py, __main__.py   the command line (python3 -m snackcheck)
  tests/            the tests (pytest), including properties (Hypothesis) and the
                    behavioural tests of the classifier
  legacy/           the canteen's first script, its recorded output and the script
                    after refactoring (L22, L26)
  tools/            small programs used in the lectures: smells.py (L8), forecast.py (L4),
                    make_history.py (L5), deps.py (L15), complexity.py (L22, L31),
                    pairwise.py (L30), mutate.py (L33), modelcheck.py (L36),
                    pipeline.py (L38: runs the steps of ci.yml here), sbom.py (L40)
  exercises/        starting files for exercises and demonstrations (L8, L23, L33, L43)
  data/             products.csv and its README.md and licence
  .github/workflows/ci.yml   the continuous integration pipeline (L38); also in ci/
  .gitignore        the files Git does not track: caches, builds, environments (L37)
  pyproject.toml    the project's metadata and the settings of pytest, Ruff, mypy, coverage
  CHANGELOG.md      what changed in each version
  SHA256SUMS        checksums of the data (sha256sum -c SHA256SUMS)

HOW TO USE IT
1. Unpack the pack (tar xzf software-engineering_course_pack.tar.gz) and go into its folder, snackcheck.
2. Make a virtual environment and install the package with its tools (Lecture 37 explains):
       python3 -m venv .venv
       source .venv/bin/activate            (on Windows: .venv\Scripts\activate)
       python3 -m pip install -e ".[dev]"
3. Check the data and run the tests:
       sha256sum -c SHA256SUMS
       python3 -m pytest -q
4. Try the checker:
       python3 -m snackcheck check 8902579000370
       python3 -m snackcheck report --guess
5. The Python programs of one unit of the notes run in order, like the cells of a
   notebook, from this folder (a later program may use the names of an earlier one in the
   same unit). Without step 2, start Python with PYTHONPATH=src so that
   "import snackcheck" finds the package.

WHAT YOU NEED
Python 3.11 or later; scikit-learn; and, for the tests and tools, pytest, Hypothesis,
coverage, mypy and Ruff (requirements.txt), and Git. The outputs in the notes were
recorded with Python 3.13, scikit-learn 1.9, pytest 9.1, Hypothesis 6.170, coverage 7.18,
mypy 2.3, Ruff 0.16 and Git 2.43; other versions can change timings, version numbers and,
rarely, the last digit of a probability.

The code is shared under the MIT licence (LICENSE). The data come from Open Food Facts and
are shared under the Open Database License (data/LICENSE_Open-Food-Facts.txt).
