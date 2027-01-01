Research Methods in AI
======================

One small study runs through the whole course: can a program guess the food group of a
packaged food from its name, and do features built from characters do this better than
features built from words? This folder holds the study from the first search in the
literature to the finished paper, so that every step can be repeated and criticised.

  rmlab/            the small programs of the course
      names.py        the data and the methods of the study (L7 to L11)
      net.py          a small neural network, for the lesson on random seeds (L10)
      stats.py        intervals, tests, corrections, power (L13 to L17)
      agree.py        agreement between raters (L4, L12)
      forking.py      flexible analysis when there is nothing to find (L17)
      litsearch.py    duplicates, screening, snowballing (L3, L4)
      refs.py         checks the references of a paper (L28)
      manifest.py     records what an experiment ran on (L19, L20)
  experiments/      e1 to e9, confirm.py (the test on the locked names), draft_run.py (how
                    not to do it) and make_ratings.py
  results/          the result files of all experiments, as used in the notes
  plan/             the preregistration, written before the locked names were used
  paper/            the sample paper twice: draft.pdf, with faults put in on purpose, and
                    final.pdf, the corrected version; with their sources
  templates/        reading note, proposal, preregistration, research log, review form,
                    record of AI use, list to go through before submission
  data/             the names, the literature search, saved references, invented ratings;
                    see data/README.md
  tests/            the tests of rmlab (pytest)
  SHA256SUMS        checksums of the data and results (sha256sum -c SHA256SUMS)

HOW TO USE IT
1. Open the programs of a lecture in Google Colab, from the page of the lecture, and run the
   first cell. It copies this folder and installs the packages.
2. On a computer of your own, make a virtual environment in this folder and install the packages:
       python3 -m venv .venv
       source .venv/bin/activate            (on Windows: .venv\Scripts\activate)
       python3 -m pip install -r requirements.txt
3. Check the files and run the tests:
       sha256sum -c SHA256SUMS
       python3 -m pytest -q
4. Repeat an experiment, for example the first one:
       python3 experiments/e1_first_run.py
   Each experiment writes its result file again. Keep a copy of results/ if you change
   anything. e1, e2, e4, e5 and e6 need less than a minute on four processor cores, e3
   and e9 one to two minutes. e7 and e7_hindi need public data sets that you
   download first; e8 needs PyTorch and a language model.
5. The Python programs of one unit of the notes run in order, like the cells of a
   notebook, from this folder (a later program may use the names of an earlier one in the
   same unit).

WHAT YOU NEED
Python 3.11 or later with NumPy, SciPy, pandas, scikit-learn, matplotlib and pytest; Git;
and, to typeset the paper, LaTeX. The outputs in the notes were recorded with Python 3.13,
NumPy 2.5, SciPy 1.18, pandas 3.0 and scikit-learn 1.10; other versions can change the
last digits.

The code and texts are shared under the MIT licence (LICENSE); the names come from Open
Food Facts and are shared under the Open Database License (data/LICENSE_Open-Food-Facts.txt).
