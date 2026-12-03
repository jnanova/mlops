Week 7 code

t21_partitions.py  Demonstration for T21 (batch scoring by partitions: the
                   6,000 test customers are split into 4 files, each file is
                   scored by a separate Python process, and the results are
                   compared with the scores of one batch). Run it in the Lab 3
                   environment, in a folder that contains
                   "default of credit card clients.xls". It creates a folder
                   t21_partitions with the saved model and eight small files.

lab7_project/      The project as it should look at the end of Lab 7
                   (Parts A to F), without the exercises of Labs 3 to 7,
                   apart from Lab 5, Exercise 4 (as in the Week 06 lab6_project).
                   It is the Week 06 lab6_project with:
                   - Dockerfile (Lab 7, D.1);
                   - requirements-service.txt: the 20 libraries that the
                     service needs, with the versions of requirements-lock.txt
                     (Lab 7, C.5);
                   - src/export_model.py (Lab 7, C.2);
                   - src/app.py, which loads the model from export/ and checks
                     its SHA-256 checksum, without MLflow (Lab 7, C.3);
                   - export/model.joblib and export/model_info.json, made by
                     src/export_model.py on the test computer (Ubuntu 24.04).
                   gitignore.txt must be renamed to .gitignore inside a project.
                   The data file is not included; see lab7_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/, mlflow.db, mlruns/ and logs/.

                   The image can be built from this folder alone:
                     cd lab7_project
                     docker build -t credit-default-service:v1 .
                     docker run -d --name credit-service -p 8000:8000 credit-default-service:v1
                   The service then answers 0.6667 for examples/customer.json.

                   Note on export/: model_info.json names the MLflow run of
                   the test computer ("run_id"). Your own project has its own
                   run, with another code. If you copy this folder, run
                   "python src/export_model.py" in your own project, which
                   writes your own export/. The tests of the web service
                   (tests/test_app.py, tests/test_latency.py) now use export/
                   and no longer need mlflow.db; tests/test_model.py still
                   needs mlflow.db, mlruns/ and the data file.

The Lab 7 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with Docker 29.9.3, after Labs 1 to 6 (with their
exercises), and gave the outputs printed in the lab sheet. The T21
demonstration was run in the Lab 3 environments of both Python versions and
gave the same output.
