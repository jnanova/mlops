"""Prepare the programs of one lecture in Google Colab: its data and modules, and the packages that Colab does not have.

    %run /content/.jnanova/colab/lecture.py <course folder> <folder of the lecture> [--pip "..."] [--apt "..."] [--extra "..."] [--postgres] [--prepare "..."]
"""
import argparse
import importlib.metadata
import os
import re
import shutil
import sys

import start
from start import REPO, ROOT, say, sh


def missing(course, pip):
    """Only the packages that Colab does not have: the others are loaded already, and they are recent enough."""
    wanted = pip.split()
    if (course / "requirements.txt").exists():
        lines = (line.split("#")[0].strip() for line in (course / "requirements.txt").read_text().splitlines())
        wanted += [line for line in lines if line]
    for want in wanted:
        try:
            importlib.metadata.version(re.split(r"[\[<>=~ ]", want)[0])
        except importlib.metadata.PackageNotFoundError:
            yield want


def main():
    p = argparse.ArgumentParser()
    p.add_argument("course")
    p.add_argument("folder")
    for name in ("pip", "apt", "extra", "prepare", "modules"):
        p.add_argument("--" + name, default="")
    p.add_argument("--postgres", action="store_true")
    p.add_argument("--editable", action="store_true", help="the course folder is a Python package")
    a = p.parse_args()

    say("Getting the files of the lecture")
    course = ROOT / a.course
    if not course.exists():
        shutil.copytree(REPO / "labs" / a.course, course, symlinks=True)
        for name in a.extra.split():
            shutil.copytree(REPO / "labs" / name, ROOT / name, symlinks=True)
    start.packages(a.apt, a.postgres)
    if a.editable:
        sh([sys.executable, "-m", "pip", "install", "-q", "-e", f"{course}[dev]"])
        if str(course / "src") not in sys.path:
            sys.path.insert(0, str(course / "src"))      # Python reads the list of installed packages only when it starts
    need = list(missing(course, a.pip))
    if need:
        say("Installing " + ", ".join(re.split(r"[<>=~ ]", n)[0] for n in need))
        sh([sys.executable, "-m", "pip", "install", "-q", *need])
    modules = str(ROOT / a.modules) if a.modules else ""
    if modules and modules not in sys.path:
        sys.path.insert(0, modules)
        os.environ["PYTHONPATH"] = modules
    command = ["bash", "-c", a.prepare]
    if a.postgres:
        start.student_account(course)
        os.environ["LOGNAME"] = "student"       # the name that the programs give to the database server
        command = ["runuser", "-u", "student", "--", *command]
    os.chdir(course)
    if a.prepare:
        sh(command)
    os.chdir(course / a.folder)
    say("Ready. Run the cells below, one after the other.")


if __name__ == "__main__":
    main()
