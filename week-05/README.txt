Week 5 code

t13_models.py      Demonstration for T13 (what each model of the Lab 2 zoo
                   contains, how well it does on new data, how long it takes
                   to score, and how much it changes when the training data
                   changes a little).
t14_features.py    Demonstration for T14 (two engineered features, one-hot
                   encoding and impact coding).
t15_evaluation.py  Demonstration for T15 (the accuracy trap, cross-validation,
                   a data leak, subgroups and the 80% rule).
                   Run each demonstration in a folder that contains
                   "default of credit card clients.xls", in the Lab 3
                   environment.

lab5_project/      The project as it should look at the end of Lab 5
                   (Parts A to G), without the exercises of Labs 3, 4 and 5.
                   It is the Week 4 lab4_project with the Lab 5 changes:
                   input_schema.json (made by src/make_schema.py),
                   src/make_schema.py, src/checks.py, src/try_checks.py,
                   src/templates/form.html, a new src/app.py, and two lines
                   added to gitignore.txt (logs/).
                   The new src/app.py also contains the route /model-info of
                   Lab 4, Exercise 4, because the Lab 5 sheet gives the whole
                   file.
                   gitignore.txt must be renamed to .gitignore inside a project
                   (files whose names start with a dot are hidden on most systems).
                   The data file is not included; see lab5_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/, mlflow.db, mlruns/ and logs/. The service (src/app.py)
                   needs mlflow.db and mlruns/ with the registered model
                   "credit-default" and its alias "champion" (Lab 3, Parts C
                   and F). It creates logs/ by itself.

The Lab 5 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with the versions in lab5_project/requirements.txt,
after Labs 1 to 4, and gave the outputs printed in the lab sheet.
