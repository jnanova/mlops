Week 9 code

demonstrations/    The demonstration of T26. Run it in the Lab 3
                   environment, in a folder that contains
                   "default of credit card clients.xls":
                   t26_inputs_review.py        T26: the champion's settings
                                               trained without AGE, without
                                               MARRIAGE, and without both;
                                               ROC AUC, recall, and the
                                               predictions of the age groups
                   The notes of T26 print the program's output and explain
                   it. The program takes about 3 seconds.

lab9_project/      The project as it should look at the end of Lab 9
                   (Parts A to J), without the exercises of Labs 3 to 9,
                   apart from Lab 5, Exercise 4 (as in the Week 08
                   lab8_project). It is the Week 08 lab8_project with:
                   - data/README.md: the review of the inputs (Lab 9, A.3);
                   - src/app.py, whose answers of /health and log lines name
                     the Git commit of the code (Lab 9, G.2);
                   - tests/test_app.py: the test of the commit (Lab 9, G.2);
                   - Dockerfile: the commit as an environment variable, and
                     the health check (Lab 9, G.3).
                   The data file is not included; see lab9_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/, mlflow.db, mlruns/ and logs/.

                   The tests run in the Lab 3 environment, from the project
                   folder. tests/test_model.py also needs the data file in
                   data/raw/, and mlflow.db and mlruns/ (the registered
                   model "credit-default" with the alias "champion"): copy
                   them from a project of Lab 3 or later. Then
                     cd lab9_project
                     python -m pytest
                   ends with "34 passed" (the 33 tests of Lab 6 and the test
                   of Lab 9, G.2). The tests of the service alone need none
                   of these files:
                     python -m pytest tests/test_app.py
                   ends with "9 passed".

                   The image can be built from this folder alone (after the
                   renaming of dockerignore.txt). Outside Git, give the
                   commit by hand:
                     cd lab9_project
                     mv dockerignore.txt .dockerignore
                     docker build --build-arg GIT_COMMIT=abc1234 --build-arg MODEL_VERSION=1 -t credit-default-service:v3 .
                     docker run -d --name try-v3 -p 8001:8000 credit-default-service:v3
                   A few seconds later (about 5 seconds on a computer with 4
                   cores), "docker ps" shows the container as "(healthy)",
                   and
                     curl http://127.0.0.1:8001/health
                   answers (the instance is the first 12 characters of the
                   container's code, different every time):
                     {"commit":"abc1234","instance":"4096120503d1","model":"credit-default","model_version":1,"status":"ok"}
                   Remove the container with "docker rm -f try-v3". (These
                   commands were run on a copy of this folder on Ubuntu 24.04
                   with Docker 29.9.3.)

The Lab 9 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with Docker 29.9.3, after Labs 1 to 8 (with their
exercises), and gave the outputs printed in the lab sheet.
