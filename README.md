# Course labs

This repository holds the code of the labs, one workspace for each course.

| Folder | What it holds |
|---|---|
| `week-01` … `week-15` | MLOps, week by week. Each folder has a `README.txt` that explains every file. |
| `labs/<course>_lab`, `labs/<course>_course_pack`, `labs/snackcheck` | The lab files of a course. Start with the README of the folder. |
| `labs/<course>_reference_release` | A checked copy of the data set that a course shares with an earlier course. |
| `lectures/` in those folders | The programs of the lecture notes: a notebook, a file of SQL or the C programs of each lecture. |
| `labs/<course>_practice` | The programs of the lecture notes, as notebooks and program files, for courses without a separate lab. |
| `.devcontainer/` | The settings of the GitHub Codespaces workspaces. |

The easiest way in is a button "Open in Codespaces" in Jnanova. It opens the right workspace for the lab or the course.

The data and the models in the lab folders have their own licences. Each `data/` and `models/` folder says which.

# MLOps

MLOps uses one case study: a bank's model that predicts whether a credit-card customer will default (fail to pay)
next month. In each week, `labN_project/` is the project as it should look at the end of Lab N. Compare it with
your own project. `tN_*.py` and `demonstrations/` are the programs shown in the theory sessions (TN means session N).

## Work in GitHub Codespaces

A codespace is a computer in the cloud that runs in your web browser. This
one has Python, Git, Docker, kubectl and minikube ready to use.

1. Press **Code**, then **Codespaces**, then **Create codespace on main**. (For another course, use the
   button on its page, or choose the course under **New with options**.)
2. Wait until the terminal shows "The lab workspace is ready."
3. Follow the lab sheet.

The workspace asks for a machine with 4 cores, because Labs 12 to 14
(Kubernetes) need it. GitHub gives each personal account a free monthly
allowance of Codespaces time and storage. Storage runs out first. So:

- Keep **one** codespace for the whole course.
- **Stop** it when you finish for the day.
- **Delete** codespaces you no longer use.

You can also do every lab on your own computer. The setup guides explain how.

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
