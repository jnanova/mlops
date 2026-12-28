"""The start step of an MLOps session: its programs, the data set, and Python with the versions of the notes.

    %run .jnanova/colab/demo.py week-08
"""
import os
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from start import ROOT, say, sh                 # noqa: E402

DATA = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
PACKAGES = "numpy==2.1.3 pandas==2.2.3 xlrd==2.0.1 scipy==1.14.1 scikit-learn==1.5.2 joblib==1.4.2 PyYAML==6.0.3".split()


def main():
    week = ROOT / ".jnanova" / sys.argv[1]
    folder = ROOT / sys.argv[1]
    say("Getting the programs of the session")
    source = week / "demonstrations" if (week / "demonstrations").is_dir() else week
    folder.mkdir(exist_ok=True)
    for path in source.iterdir():
        if path.is_file() and path.name != "README.txt" and not (folder / path.name).exists():
            shutil.copy(path, folder)
    for name in ("examples/customer.json", "export/model.joblib"):
        for path in week.glob(f"lab*_project/{name}"):
            if not (folder / path.name).exists():
                shutil.copy(path, folder)
    os.chdir(folder)
    if not list(folder.glob("*.xls")):
        say("Getting the data set")
        sh(f"curl -sSfL --retry 3 -o data.zip {DATA} && python3 -m zipfile -e data.zip . && rm data.zip")
    env = ROOT / ".venv-notes"
    if not (env / "bin/python").exists():
        say("Installing Python with the versions of the notes")
        sh("command -v uv > /dev/null || pip install -q uv")
        sh(["uv", "venv", "-q", "--python", "3.12", str(env)])
        sh(["uv", "pip", "install", "-q", "--python", str(env / "bin/python"), *PACKAGES])
    os.environ["VIRTUAL_ENV"] = str(env)
    if str(env / "bin") not in os.environ["PATH"]:
        os.environ["PATH"] = f"{env}/bin:{os.environ['PATH']}"
    os.environ["MPLBACKEND"] = "Agg"
    say("Ready. Run the cells below, one after the other.")


if __name__ == "__main__":
    main()
