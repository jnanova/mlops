Week 6 code

t16_production.py  Demonstration for T16 (three candidate models seen from
                   production: ROC AUC, file size, training time and scoring
                   time; dynamic quantization of the PyTorch network; where
                   the computer time goes). Run it in the Lab 3 environment.
t16_onnx.py and requirements-onnx-demo.txt
                   Optional ONNX demonstration for T16. It needs its own
                   virtual environment (not the project's .venv):
                     python3 -m venv ~/onnx-demo
                     source ~/onnx-demo/bin/activate
                     pip install -r requirements-onnx-demo.txt
                     python t16_onnx.py
t17_acceptance.py  Demonstration for T17 (ten acceptance checks applied to
                   four candidate models; reproducibility check). Run it in
                   the Lab 3 environment.
t18_safety.py      Demonstration for T18 (probing, a nearest-neighbour model
                   that leaks its training data, anomaly detection, a band of
                   uncertain probabilities, calibration). Run it in the Lab 3
                   environment, with a copy of examples/customer.json from the
                   project in the same folder.
                   Run each demonstration in a folder that contains
                   "default of credit card clients.xls".

lab6_project/      The project as it should look at the end of Lab 6
                   (Parts A to F), without the exercises of Labs 3 to 6,
                   apart from Lab 5, Exercise 4 (see the first point below).
                   It is the Week 5 lab5_project with:
                   - src/app.py with the log of refused requests (Lab 5,
                     Exercise 4), which the tests of Lab 6 need;
                   - pytest.ini, and the folder tests/ with test_checks.py,
                     test_model.py, test_app.py and test_latency.py;
                   - pytest==9.1.1 added to requirements.txt, and the four new
                     libraries (iniconfig, pluggy, Pygments, pytest) in
                     requirements-lock.txt;
                   - two lines added to gitignore.txt (.pytest_cache/).
                   requirements-lock.txt is the one made on Ubuntu 24.04
                   (Python 3.12). On Ubuntu 22.04 (Python 3.10), a few
                   libraries have other versions (Lab 3); make the lock file
                   there with the command of Lab 3, A.5.
                   gitignore.txt must be renamed to .gitignore inside a project.
                   The data file is not included; see lab6_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/, mlflow.db, mlruns/ and logs/. test_checks.py needs
                   none of them; test_model.py needs mlflow.db, mlruns/ (the
                   registered model "credit-default" with the alias "champion")
                   and the data file; test_app.py and test_latency.py need
                   mlflow.db and mlruns/.

The Lab 6 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with the versions in lab6_project/requirements.txt,
after Labs 1 to 5, and gave the outputs printed in the lab sheet.
