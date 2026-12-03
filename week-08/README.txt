Week 8 code

demonstrations/    The seven demonstrations of T22 to T24. Run them in the
                   Lab 3 environment, in a folder that contains
                   "default of credit card clients.xls" (and, for
                   t22_online.py, customer.json, which is a copy of
                   examples/customer.json of the project):
                   t22_data_needed.py          T22: ROC AUC for training sets of
                                               different sizes
                   t22_outcomes_needed.py      T22: how much the ROC AUC of groups
                                               of different sizes varies
                   t22_online.py               T22: a logistic regression that
                                               learns batch by batch (online
                                               learning)
                   t23_drift_experiment.py     T23: the champion's settings trained
                                               on one part of the customers and
                                               used on another part
                   t24_chi_squared_by_hand.py  T24: the chi-squared test for
                                               MARRIAGE, step by step
                   t24_drift_tests.py          T24: drift tests on two batches,
                                               and a domain classifier
                   t24_online_eval.py          T24: champion and challenger on the
                                               same requests (online evaluation)
                   The notes of T22 to T24 print each program's output and
                   explain it. Each program takes a few seconds.

lab8_project/      The project as it should look at the end of Lab 8
                   (Parts A to H), without the exercises of Labs 3 to 8,
                   apart from Lab 5, Exercise 4 (as in the Week 07 lab7_project).
                   It is the Week 07 lab7_project with:
                   - dockerignore.txt: the file .dockerignore of Lab 8, B.2.
                     It must be renamed to .dockerignore inside a project
                     (as gitignore.txt to .gitignore);
                   - src/app.py, whose answers of /health and log lines name
                     the copy of the service (Lab 8, B.3);
                   - Dockerfile: a user without administrator rights, one
                     thread per prediction, the folder of the logs, and the
                     labels (Lab 8, B.4);
                   - nginx/default.conf and compose.yaml (Lab 8, F.2 and F.3).
                   The data file is not included; see lab8_project/data/README.md.
                   Not included either, because they are listed in .gitignore:
                   models/, mlflow.db, mlruns/ and logs/.

                   The image can be built from this folder alone (after the
                   renaming of dockerignore.txt):
                     cd lab8_project
                     mv dockerignore.txt .dockerignore
                     docker build -t credit-default-service:v2 .
                     docker volume create credit-logs
                     docker compose up -d
                   The service then answers 0.6667 for examples/customer.json
                   at http://127.0.0.1:8080/predict. Stop it with
                   "docker compose down". (These commands were run on a copy
                   of this folder on Ubuntu 24.04 with Docker 29.9.3. Compose
                   names the containers after the folder, here
                   lab8_project-service-1 and lab8_project-proxy-1.)

The Lab 8 code was run on fresh Ubuntu 24.04 (Python 3.12.3) and Ubuntu 22.04
(Python 3.10.12) systems with Docker 29.9.3, after Labs 1 to 7 (with their
exercises), and gave the outputs printed in the lab sheet. The demonstrations
were run in the Lab 3 environments of both Python versions and gave the same
output.
