# MLOps labs

This repository holds the code of the MLOps course, week by week. The whole
course uses one case study: a bank's model that predicts whether a
credit-card customer will default (fail to pay) next month.

## What is in each folder

| Folder | What it holds |
|---|---|
| `week-01` … `week-14` | The code of each week. Each folder has a `README.txt` that explains every file. |
| `week-NN/labN_project/` | The project as it should look at the end of Lab N. Compare it with your own project. |
| `week-NN/tN_*.py`, `week-NN/demonstrations/` | The programs shown in the theory sessions (TN means session N). |
| `.devcontainer/` | The settings of the GitHub Codespaces workspace. |

## Work in GitHub Codespaces

A codespace is a computer in the cloud that runs in your web browser. This
one has Python, Git, Docker, kubectl and minikube ready to use.

1. Press **Code**, then **Codespaces**, then **Create codespace on main**.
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
