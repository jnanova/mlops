Week 11 code

demonstrations/    The five demonstrations of T31 to T33. Run them in the
                   Lab 3 environment. The two programs that read the data
                   need a folder that contains
                   "default of credit card clients.xls":
                   t31_collaborative_filtering.py  T31: user-based
                                               collaborative filtering on a
                                               small invented table (five
                                               customers, five products),
                                               and a business rule after it
                                               (no data file)
                   t32_customer_vector.py      T32: the history of each
                                               customer as one row of numbers
                                               of fixed length (reads the
                                               data file)
                   t32_sample_size.py          T32: how many customers an A/B
                                               test of two offers needs (no
                                               data file)
                   t33_pipeline_per_client.py  T33: one pipeline copied for
                                               four "banks" that may not share
                                               data (reads the data file)
                   t33_bandit.py               T33: a multi-armed bandit
                                               against a fixed equal split
                                               (no data file)
                   The notes of T31 to T33 print each program's output and
                   explain it. On the test computer the programs took 0.1,
                   1.7, 0.5, 2.7 and 0.9 seconds (Python 3.12); the outputs
                   were the same with Python 3.10.

lab11_project/     The project as it should look at the end of Lab 11,
                   without the exercises of Labs 3 to 11, apart from Lab 5,
                   Exercise 4 (as in the Week 10 lab10_project). It is the
                   Week 10 lab10_project with:
                   - .github/workflows/ci.yml: the workflow of continuous
                     integration (Lab 11). The name of the folder .github
                     starts with a dot, so it is hidden: on Linux, "ls -a"
                     shows it, and in the file manager Ctrl+H shows hidden
                     files;
                   - src/check_training.py: the training check (Lab 11).
                   The commit of Lab 11, Part E and its revert leave the
                   files as they were. The data file is not included; see
                   lab11_project/data/README.md. As in the earlier weeks,
                   .gitignore and .dockerignore are named gitignore.txt and
                   dockerignore.txt here; rename them before use.

                   Tested on a copy of this folder, with the data file in
                   data/raw/, in the Lab 3 environment (Python 3.12):
                     cd lab11_project
                     python -m pytest --ignore=tests/test_model.py --ignore=tests/test_export.py
                   ends with "25 passed" (the sheet shows 28: the project of
                   the test also had the three tests of the exercises of
                   Labs 6 and 8 in tests/test_app.py), and
                     python src/check_training.py
                   prints
                     ROC AUC:                0.780 (must be at least 0.77)
                     Recall:                 0.362 (must be at least 0.35)
                     Largest difference from export/model.joblib: 0.0e+00 (must be at most 1e-06)
                     Training check passed.

lab11_steps/       gitlab-ci.yml: the same pipeline for GitLab CI/CD
                   (Lab 11, Part G). GitLab reads it when it is saved as
                   .gitlab-ci.yml in the main folder of the repository. It
                   was NOT run for these notes (the course runs its
                   pipeline on GitHub): it was checked against the schema
                   of the file that GitLab publishes, and its commands are
                   those of .github/workflows/ci.yml, which ran on GitHub.

The Lab 11 steps were run on an Ubuntu 24.04 virtual machine, with the runs
of CI on GitHub's machines, and gave the outputs printed in the lab sheet.
