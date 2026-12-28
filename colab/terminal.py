"""Prepare a course whose labs work in the Terminal of Colab: MLOps, and Computing Tools for AI.

The labs of such a course continue one folder. It is saved as one archive in Google Drive, with its Git history.
    %run /content/.jnanova/colab/terminal.py mlops 5 [--fresh]
"""
import argparse
import datetime
import hashlib
import os
import pathlib
import shutil
import subprocess
import tarfile

import start
from start import REPO, ROOT, Work, connect_drive, say, sh

HOME = pathlib.Path.home()
COURSES = {
    "mlops": ("mlops/credit-default-mlops", [".gitconfig"]),
    "computing-tools-for-ai": ("course", [".gitconfig", ".vimrc", ".tmux.conf", ".bash_aliases"]),
}
SKIP = {".venv", "__pycache__", ".pytest_cache", ".ipynb_checkpoints"}


class Archive(Work):
    """The same work as start.Work, for a whole folder: saved.tar.gz, and the one before it."""

    def __init__(self, folder, others, saved):
        super().__init__(folder, None, saved)
        self.others = others
        self.last = None

    def state(self):
        h = hashlib.sha256()
        for top in [self.folder] + [HOME / o for o in self.others]:
            paths = [top] if top.is_file() else sorted(p for p in top.rglob("*") if not SKIP & set(p.relative_to(top).parts))
            for p in paths:
                s = p.lstat()
                h.update(f"{p}|{s.st_size}|{s.st_mtime_ns}|{s.st_mode}\n".encode())
        return h.hexdigest()

    def bring_back(self):
        if not self.saved.exists():
            return False
        if self.folder.exists():
            shutil.move(self.folder, ROOT / f"earlier-{datetime.datetime.now():%H%M%S}")
        with tarfile.open(self.saved) as t:
            t.extractall(HOME, filter="tar")
        return True

    def save(self):
        with self.lock:
            if not self.folder.exists() or not any(self.folder.iterdir()):
                return
            now = self.state()
            if now == self.last:
                return
            local = ROOT / ".saving.tar.gz"
            with tarfile.open(local, "w:gz", compresslevel=3) as t:
                for name in [str(self.folder.relative_to(HOME)), *self.others]:
                    if (HOME / name).exists():
                        t.add(HOME / name, name, filter=lambda i: None if SKIP & set(pathlib.PurePath(i.name).parts) else i)
            self.saved.parent.mkdir(parents=True, exist_ok=True)
            part = self.saved.with_name("saving.tmp")
            shutil.copyfile(local, part)
            if self.saved.exists():
                os.replace(self.saved, self.saved.with_name("saved-before.tar.gz"))
            os.replace(part, self.saved)
            self.last = now


def python312():
    """The Python of the labs, with venv, wherever Colab keeps its own."""
    sh("command -v uv > /dev/null || pip install -q uv")
    sh(["uv", "python", "install", "-q", "3.12"])
    found = sh(["uv", "python", "find", "--managed-python", "3.12"]).strip()
    folder = ROOT / ".bin"
    folder.mkdir(exist_ok=True)
    for name in ("python3", "python3.12"):
        link = folder / name
        link.unlink(missing_ok=True)
        link.symlink_to(found)
    return str(folder)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("course", choices=COURSES)
    p.add_argument("lab", type=int)
    p.add_argument("--fresh", action="store_true")
    a = p.parse_args()
    shell = get_ipython()       # noqa: F821
    name, others = COURSES[a.course]
    folder = HOME / name
    start.unwatch(shell)
    ready = ROOT / f".{a.course}-ready"       # this machine already has the student's own folder, for example after a restart of the session
    again = ready.exists() and folder.exists() and not a.fresh

    say("1/4  Connecting to your Google Drive. Please allow it in the window that opens.")
    home = connect_drive()
    store = home / "Jnanova" / a.course if home else None
    saved = store / "saved.tar.gz" if store else ROOT / "none"
    if a.fresh and saved.exists():
        kept = store / f"saved-until-{datetime.datetime.now():%Y-%m-%d-%H%M%S}.tar.gz"
        os.replace(saved, kept)
        say(f"     Your earlier work is kept in Google Drive as {kept.name}.")
    if a.fresh and folder.exists():
        shutil.move(folder, ROOT / f"earlier-{datetime.datetime.now():%H%M%S}")

    say("2/4  Installing what the lab needs. This can take a few minutes.")
    bin_folder = python312()
    path = [str(HOME / ".venv/bin")] if a.course != "mlops" else []
    path.append(bin_folder)
    now = [x for x in os.environ["PATH"].split(":") if x not in path]
    env = {"PATH": ":".join(path + now), "DEBIAN_FRONTEND": "noninteractive", "MPLBACKEND": "Agg", "PYTHONPATH": ""}      # not the modules of Colab
    os.environ.update(env)
    start.packages("sudo git nano curl unzip", False)

    say("3/4  Getting the files of the lab")
    work = Archive(folder, others, saved)
    back = False
    if a.course == "mlops":
        folder.parent.mkdir(parents=True, exist_ok=True)
        if not again:
            back = work.bring_back()
        if back and (folder / "requirements-lock.txt").exists() and not (folder / ".venv").exists():
            sh(f"cd {folder} && python3 -m venv .venv && .venv/bin/pip install -q -r requirements-lock.txt")
        if not folder.exists():
            sh(["bash", str(REPO / ".devcontainer/mlops-lab.sh")], env=dict(os.environ, MLOPS_LAB=str(a.lab)))
        begin = folder if folder.exists() else folder.parent
    else:
        if not again:
            settings = dict(LAB_APT=TOOLS_APT, LAB_PIP=TOOLS_PIP, LAB_FOLDERS="computing-tools-for-ai_practice",
                            LAB_COURSE_FOLDER="1" if a.lab > 1 else "")
            if not (HOME / ".venv").exists():
                sh(["bash", str(REPO / ".devcontainer/lab-setup.sh")], env=dict(os.environ, **settings))
            back = work.bring_back()
        subprocess.run(["bash", str(REPO / ".devcontainer/practice-server.sh")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        begin = folder if folder.exists() else HOME
    start.terminal({"PATH": env["PATH"], "MPLBACKEND": "Agg", "PYTHONPATH": ""}, begin)
    os.chdir(begin)

    if home:
        ready.touch()
        start.watch(shell, work)
        say("4/4  Ready. " + ("Your saved work is back." if back else "" if again else "This is the starting point of the lab."))
        say(f"     Your work is saved by itself in Google Drive, in the folder Jnanova/{a.course}.")
    else:
        say("4/4  Ready, but NOT connected to Google Drive. Your work will be lost when you leave.")
        say("     To save it, run this cell again and allow Google Drive.")
    say("     Now open the Terminal: the button is at the bottom of the page.")


TOOLS_APT = ("git make gcc nano vim tmux pandoc rsync openssh-client openssh-server openssl file tree bc zip unzip jq dos2unix procps "
             "man-db manpages texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended lmodern latexmk poppler-utils")
TOOLS_PIP = "jupyterlab nbconvert nbstripout numpy pandas matplotlib"

if __name__ == "__main__":
    main()
