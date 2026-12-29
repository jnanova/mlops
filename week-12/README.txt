Week 12 code

demonstrations/    The demonstrations of T34 and T35. Run them in the Lab 3
                   environment:
                   t34_aggregation.py          T34: a forecast for a group is
                                               easier than a forecast for one
                                               customer, and forecasts at two
                                               levels must add up (run it in a
                                               folder that contains
                                               "default of credit card
                                               clients.xls")
                   t35_make_data.py            T35: invents four years of
                                               hourly electricity consumption
                                               and writes consumption.csv (the
                                               numbers are not those of any
                                               real region)
                   t35_forecast.py             T35: a mid-term model, short-
                                               term corrections, monitoring
                                               with an alarm for a rupture,
                                               and a fallback (reads
                                               consumption.csv; run it in the
                                               same folder, after
                                               t35_make_data.py)
                   T36 has no program. The notes of T34 and T35 print each
                   program's output and explain it. On the test computer the
                   programs took 2.1, 0.5 and 1.1 seconds (Python 3.12); the
                   outputs were the same with Python 3.10.

lab12_project/     The project as it should look at the end of Lab 12,
                   without the exercises (as in the Week 11 lab11_project).
                   It is the Week 11 lab11_project with the new folder k8s/:
                   - k8s/logs.yaml: the storage for the prediction log (a
                     PersistentVolumeClaim);
                   - k8s/deployment.yaml: the Deployment with 2 replicas;
                   - k8s/service.yaml: the Service of type NodePort (port
                     30080).
                   In the line "image:" of k8s/deployment.yaml, replace
                   "your-user" with the GitHub user name (in small letters)
                   and TAG with the tag of the image (Lab 12, Part C).
                   Lab 12 does not change any other file. The exercises of
                   Lab 12 do not change the committed files.
                   As in the Week 11 lab11_project, the workflow is in the
                   hidden folder .github, and .gitignore and .dockerignore
                   are named gitignore.txt and dockerignore.txt.

The Lab 12 steps were run on fresh Ubuntu 24.04 and Ubuntu 22.04 systems
(GitHub's machines) with Docker 29.9.3, kubectl and minikube installed as in
the Set-Up Guide, Part 3, and the git steps on an Ubuntu virtual machine; they
gave the outputs printed in the lab sheet.
