Week 13 code

demonstrations/    The demonstrations of T37 and T39. Run them in the Lab 3
                   environment, in a folder that contains
                   "default of credit card clients.xls" and the file
                   model.joblib of the project's folder export/ (Lab 7):
                   t37_model_card.py           T37: every number of the model
                                               card of our champion
                   t39_fallback.py             T39: how good simple rules are
                                               as the degraded mode (fallback)
                                               of the service
                   T38 has no program. The notes of T37 and T39 print each
                   program's output and explain it. On the test computer the
                   programs took 1.6 and 1.7 seconds (Python 3.12); the
                   outputs were the same with Python 3.10.

lab13_project/     The project as it should look at the end of Lab 13,
                   without the exercises (as in the Week 12 lab12_project).
                   It is the Week 12 lab12_project with these files of k8s/:
                   - k8s/deployment.yaml: with the readiness and liveness
                     probes, the requests and limits, the preStop wait, and
                     the ConfigMap mounted as /app/config.yaml (Lab 13,
                     Parts B and E);
                   - k8s/settings.yaml: the ConfigMap credit-settings with
                     the threshold 0.5 (Part E);
                   - k8s/hpa.yaml: the HorizontalPodAutoscaler, 2 to 5 Pods
                     at 50% (Part F).
                   k8s/logs.yaml and k8s/service.yaml are those of Lab 12.
                   In the line "image:" of k8s/deployment.yaml, replace
                   "your-user" and TAG as in Lab 12 (at the end of Lab 13
                   the tag is that of the image of Lab 12, Part I, NEW-TAG
                   in the sheet). The exercises of Lab 13 do not change the
                   committed files.
                   As in the Week 11 lab11_project, the workflow is in the
                   hidden folder .github, and .gitignore and .dockerignore
                   are named gitignore.txt and dockerignore.txt.

The Lab 13 steps were run on fresh Ubuntu 24.04 and Ubuntu 22.04 systems
(GitHub's machines), after Lab 12 with its exercises, and the git steps on an
Ubuntu virtual machine; they gave the outputs printed in the lab sheet.
