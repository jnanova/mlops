Week 3 code

t7_eda.py          Demonstration for T7 (exploring the data).
t8_explain.py      Demonstration for T8 (four explainability methods).
t9_save_models.py, t9_load_models.py, t9_batch_vs_single.py
                   Demonstrations for T9. t9_load_models.py also needs a
                   second environment with scikit-learn 1.6.1.
                   Run the T7, T8 and T9 demonstrations in a folder that
                   contains "default of credit card clients.xls", in the
                   Lab 2 environment (except where T9 says otherwise).

lab3_project/      The project as it should look at the end of Lab 3
                   (Parts A to G), without the exercises.
                   gitignore.txt must be renamed to .gitignore inside a project
                   (files whose names start with a dot are hidden on most systems).
                   The data file is not included; see lab3_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/ (made by "python src/zoo.py" and
                   "python src/nn_model.py"), mlflow.db and mlruns/ (made by
                   "python src/train.py ..." in Part C).
                   reports/ holds the results recorded in Git in Lab 2. The
                   train_seconds column will be different on every computer.

The Lab 3 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with the versions in lab3_project/requirements.txt
(the Lab 2 versions, plus mlflow 3.15.2 and PyYAML 6.0.3), and gave the
outputs printed in the lab sheet.
