Responsible and Human-centred AI
================================

The data and the one small module that the programs of the notes use.

  rai.py          import rai: loads the data (load_loans, load_food, load_register, load_clinic) and has two helpers
                  for the lender's model (loan_features, loan_split). Nothing in it hides a method of the course.
  data/           the four data files and data/README.md, which describes every column
  make_data/      the seeded programs that made the three made-up files (they give the same files again)
  SHA256SUMS      the checksums of the files of data/ (check them: sha256sum -c SHA256SUMS)
  requirements.txt  the Python packages the programs need (python3 -m pip install -r requirements.txt)

HOW TO USE IT
1. Open the programs of a lecture in Google Colab, from the page of the lecture, and run the first cell. It copies this
   folder to /content/responsible-ai_course_pack, and "import rai" works in every cell after it.
2. Check the data, in this folder:   sha256sum -c SHA256SUMS        (every line must end with "OK")
3. On a computer of your own, start Python in this folder (or set PYTHONPATH to it), so that "import rai" finds rai.py:
       cd responsible-ai_course_pack
       python3
       >>> import rai
       >>> rai.load_loans().shape
       (20000, 12)
4. The programs of one unit of the notes run in order, like the cells of a notebook: a later program may use the
   names of an earlier one in the same unit (the notes say so when it does). A notebook (Jupyter) started in this
   folder is a good way to run them.

WHAT YOU NEED
Python 3.11 or later with NumPy, pandas, scikit-learn and SciPy. The outputs printed in the notes were
recorded with Python 3.13, NumPy 2.5, pandas 3.0, scikit-learn 1.9 and SciPy 1.18; with other
versions the last digits of a few results can differ.

The food data come from Open Food Facts and are shared under the Open Database License (data/LICENSE_Open-Food-Facts.txt).
The loan, register and clinic data are made up and describe no real people.
