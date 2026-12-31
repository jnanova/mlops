# Course labs

This repository holds the code of the labs of the courses in Jnanova.

| Folder | What it holds |
|---|---|
| `week-01` … `week-15` | MLOps, week by week. Each folder has a `README.txt` that explains every file. |
| `labs/<course>_lab`, `labs/<course>_course_pack`, `labs/snackcheck`, `labs/names-study` | The lab files of a course. Start with the README of the folder. |
| `labs/<course>_reference_release` | A checked copy of the data set that a course shares with an earlier course. |
| `lectures/` in those folders | The programs of the lecture notes: a notebook, a file of SQL or the C programs of each lecture. |
| `labs/<course>_practice` | The programs of the lecture notes, as notebooks and program files, for courses without a separate lab. |
| `colab/<course>` | A notebook for each lab and for each lecture with programs. They run in Google Colab. |
| `docker-labs/`, `.devcontainer/` | The settings of the workspace for MLOps Labs 7 to 14, and of workspaces in GitHub Codespaces for the other labs. |

The easiest way in is the button on the page of a lab in Jnanova. It opens the notebook of the lab in Google Colab, a free service of Google that runs
programs in the browser. There is nothing to install. The work of each student is saved in their own Google Drive.

The data and the models in the lab folders have their own licences. Each `data/` and `models/` folder says which.

# MLOps

MLOps uses one case study: a bank's model that predicts whether a credit-card customer will default (fail to pay)
next month. In each week, `labN_project/` is the project as it should look at the end of Lab N. Compare it with
your own project. `tN_*.py` and `demonstrations/` are the programs shown in the theory sessions (TN means session N).

## Where the labs run

- **Labs 1 to 6 and Lab 15** run in Google Colab: `colab/mlops/`.
- **Labs 7 to 14** use Docker and Kubernetes, which Google Colab cannot run. They share one workspace in GitHub Codespaces, a computer that
  you use in the browser. The pages of these labs in Jnanova show how to make it, how your work is saved, and how to stay within the free
  allowance of GitHub.

You can also do every lab on your own computer. The set-up guides explain how.

## The data

The data file is not stored here. Download it from the UCI Machine Learning
Repository and check its SHA-256 checksum (a fingerprint of the file):

```bash
mkdir -p data/raw
curl -sSfL -o data.zip https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip
python3 -m zipfile -e data.zip data/raw/
echo "30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933  data/raw/default of credit card clients.xls" | sha256sum -c
```

The last command must print `OK`.

Data: "Default of Credit Card Clients", UCI Machine Learning Repository
(dataset 350), by I. C. Yeh, licensed under CC BY 4.0.

## Hidden files

In the lab projects, `.gitignore` and `.dockerignore` are stored as
`gitignore.txt` and `dockerignore.txt`. Rename them when you copy a project:

```bash
mv gitignore.txt .gitignore
mv dockerignore.txt .dockerignore
```
