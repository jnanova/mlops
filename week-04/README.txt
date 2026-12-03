Week 4 code

t10_monitoring.py  Demonstration for T10 (three points of view on monitoring).
t11_retrain_checks.py
                   Demonstration for T11 (checking new training data,
                   retraining, and comparing the new version with the
                   current one on the same data).
                   Run the T10 and T11 demonstrations in a folder that
                   contains "default of credit card clients.xls", in the
                   Lab 3 environment.
t12_lineage.py     Demonstration for T12 (the lineage of the champion model).
                   Copy it into the project folder of a finished Lab 3
                   project and run it there, with the virtual environment
                   active: python t12_lineage.py

lab4_project/      The project as it should look at the end of Lab 4
                   (Parts A to G), without the exercises of Labs 3 and 4.
                   It is the Week 3 lab3_project with the Lab 4 changes:
                   requirements.txt (Flask and requests added), src/app.py,
                   src/client.py and examples/customer.json.
                   requirements-lock.txt is unchanged from Lab 3.
                   gitignore.txt must be renamed to .gitignore inside a project
                   (files whose names start with a dot are hidden on most systems).
                   The data file is not included; see lab4_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/, mlflow.db and mlruns/. The service (src/app.py)
                   needs mlflow.db and mlruns/ with the registered model
                   "credit-default" and its alias "champion" (Lab 3, Parts C
                   and F).

The Lab 4 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with the versions in lab4_project/requirements.txt,
after Labs 1 to 3, and gave the outputs printed in the lab sheet.
