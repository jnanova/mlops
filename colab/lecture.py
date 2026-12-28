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


MODULES = {"scikit-learn": "sklearn", "scikit-image": "skimage", "umap-learn": "umap", "pillow": "PIL"}
KEEP = {"torch", "torchvision", "transformers", "tokenizers", "safetensors"}      # large, and those of Colab fit together


def needed(course, pip):
    """The packages that Colab does not have, and those that it has in another version than the notes.

    A package that this session has already loaded stays as it is: a new version would need a restart."""
    wanted = pip.split()
    if (course / "requirements.txt").exists():
        lines = (line.split("#")[0].strip() for line in (course / "requirements.txt").read_text().splitlines())
        wanted += [line for line in lines if line]
    for want in wanted:
        name, version = re.fullmatch(r"([\w.-]+)(?:\[.*\])?(?:==(\S+))?.*", want).groups()
        try:
            here = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            yield want
            continue
        loaded = MODULES.get(name, name.replace("-", "_")) in sys.modules
        if version and version != here and name not in KEEP and not loaded:
            yield want


def main():
    p = argparse.ArgumentParser()
    p.add_argument("course")
    p.add_argument("folder")
    for name in ("pip", "newer", "apt", "extra", "prepare", "modules"):
        p.add_argument("--" + name, default="")
    p.add_argument("--postgres", action="store_true")
    p.add_argument("--rars", action="store_true", help="the simulator that runs RISC-V programs")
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
    need = list(needed(course, a.pip)) + a.newer.split()
    if need:
        say("Installing " + ", ".join(re.split(r"[\[<>=~ ]", n)[0] for n in need))
        sh([sys.executable, "-m", "pip", "install", "-q", *need])
    rars = ROOT / "rars.jar"
    if a.rars and not rars.exists():
        sh(["curl", "-sSfL", "-o", str(rars), "https://github.com/TheThirdOne/rars/releases/download/v1.6/rars1_6.jar"])
    modules = str(ROOT / a.modules) if a.modules else ""
    if modules and modules not in sys.path:
        sys.path.insert(0, modules)
        os.environ["PYTHONPATH"] = modules
    if a.postgres:
        os.environ.update(start.student_account(course))
    os.chdir(course)
    if a.prepare:
        sh(["bash", "-c", a.prepare])
    os.chdir(course / a.folder)
    say("Ready. Run the cells below, one after the other.")


if __name__ == "__main__":
    main()
