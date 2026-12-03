Week 10 code

demonstrations/    The four demonstrations of T28 to T30. Run them in the
                   Lab 3 environment, in a folder that contains
                   "default of credit card clients.xls":
                   t28_stages_and_target.py    T28: scores at different stages
                                               (the inputs that a model may use
                                               at each stage), and what our
                                               target says, compared with the
                                               payment history
                   t29_calibration.py          T29: the calibration of our
                                               models' probabilities, before
                                               and after
                   t29_selection_bias.py       T29: selection bias when a model
                                               decides who is accepted, and
                                               reweighting
                   t30_stability.py            T30: measures of data drift (PSI,
                                               CSI, Kolmogorov-Smirnov,
                                               Wasserstein) and of performance
                                               (ROC AUC, Gini, Kolmogorov-Smirnov)
                   The notes of T28 to T30 print each program's output and
                   explain it. Each program takes about 2 to 3 seconds.

lab10_project/     The project as it should look at the end of Lab 10
                   (Parts A to G), without the exercises of Labs 3 to 10,
                   apart from Lab 5, Exercise 4 (as in the Week 09
                   lab9_project). It is the Week 09 lab9_project with the
                   new folder swarm/:
                   - swarm/stack.yaml: the stack file at the end of Part E
                     (blue with 0 copies, green with 3, and nginx);
                   - swarm/settings/: the four settings of nginx (blue.conf,
                     canary.conf, affinity.conf, green.conf);
                   - swarm/proxy/default.conf: the setting in use at the end
                     of the lab, the same as green.conf.
                   Lab 10 does not change any other file: the tests and the
                   image are those of Lab 9 (see the Week 09 README).

The stack can be started from lab10_project alone, on a computer with the
state at the end of Lab 9 (the swarm, the service "registry" with the images
v2 and v3, and the volume "credit-logs"):
  cd lab10_project
  docker stack deploy -c swarm/stack.yaml credit
After about 7 seconds on a real computer with 4 cores, "docker stack services
credit" shows credit_blue with 0/0, credit_green with 3/3 and credit_proxy
with 1/1, and
  curl http://127.0.0.1:8080/health
answers from v3, with the commit of the image (here aa69f24; the instance is
credit_green-1, -2 or -3):
  {"commit":"aa69f24","instance":"credit_green-3","model":"credit-default","model_version":1,"status":"ok"}
Remove it with "docker stack rm credit". (These commands were run on a copy
of this folder on Ubuntu 24.04 with Docker 29.9.3.)

The Lab 10 steps were run on fresh Ubuntu 24.04 and Ubuntu 22.04 systems with
Docker 29.9.3, after Labs 1 to 9 (with their exercises), and gave the outputs
printed in the lab sheet.
