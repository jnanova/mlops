Week 14 code

demonstrations/    t40_compare.py: the second half of the demonstration of
                   T40 (row 7 for the young customers, the importance of the
                   inputs, and a challenger compared with the champion on the
                   same customers). Run it in the Lab 3 environment, in a
                   folder that contains "default of credit card clients.xls"
                   and the file model.joblib of the project's folder export/
                   (Lab 7). On the test computer it took about 5 seconds; the
                   output was the same with Python 3.12 and Python 3.10.
                   The first half of the demonstration (the service, two
                   batches of 1,000 customers, and the drift check of each
                   batch) uses lab14_project.

lab14_project/     The project as it should look at the end of Lab 14,
                   without the exercises (as in the Week 13 lab13_project).
                   It is the Week 13 lab13_project with:
                   - src/drift_check.py: the drift check of rows 5 and 6 of
                     the monitoring plan (T38);
                   - src/send_customers.py: the program that sends test
                     customers to the service;
                   - tests/test_drift_check.py: the three tests of the
                     drift check;
                   - k8s/deployment.yaml: the tag TAG14 (the image of the
                     commit of Lab 14, Part B) in the line "image:".
                   In Lab 14, B.1, you copy only the three files
                   src/drift_check.py, src/send_customers.py and
                   tests/test_drift_check.py. src/drift_check.py reads the
                   times of the log with format="ISO8601". You write your own
                   drift report in reports/drift_report.md.
                   As in the Week 11 lab11_project, the workflow is in the
                   hidden folder .github, and .gitignore and .dockerignore
                   are named gitignore.txt and dockerignore.txt.

                   Tested on a copy of this folder, with the data file in
                   data/raw/, in the Lab 3 environment (Python 3.12):
                     cd lab14_project
                     python -m pytest --ignore=tests/test_model.py --ignore=tests/test_export.py
                   ends with "28 passed" (the 25 tests of Week 11 and the 3
                   tests of the drift check; the sheet shows 31, with the
                   tests of the exercises).

The Lab 14 steps were run on fresh Ubuntu 24.04 and Ubuntu 22.04 systems
(GitHub's machines), after Labs 12 and 13 with their exercises, and the git
steps, the tests and --help on an Ubuntu virtual machine; they gave the
outputs printed in the lab sheet.
