"""A small record of what an experiment ran on, written next to its results."""
import hashlib
import json
import platform
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

from . import ROOT

PACKAGES = ("numpy", "scipy", "pandas", "scikit-learn")


def sha256(path):
    """The SHA-256 fingerprint of a file: any change of the file changes it."""
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def commit():
    """The commit of the code, with "+changes" if files were edited since; or None."""
    def git(*words):
        return subprocess.run(["git", "-C", str(ROOT), *words], capture_output=True,
                              text=True, check=True).stdout.strip()
    try:
        return git("rev-parse", "HEAD") + ("+changes" if git("status", "-s") else "")
    except (OSError, subprocess.CalledProcessError):
        return None


def manifest(inputs=(), **settings):
    """A dictionary with the command, versions, input fingerprints and settings."""
    return {"command": " ".join(sys.argv), "time": time.strftime("%Y-%m-%d %H:%M %z"),
            "commit": commit(), "python": platform.python_version(),
            "machine": f"{platform.system()} {platform.machine()}",
            "packages": {p: version(p) for p in PACKAGES},
            "inputs": {Path(p).name: sha256(p) for p in inputs}, "settings": settings}


def save(path, inputs=(), **settings):
    """Write the manifest as a JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest(inputs, **settings), f, indent=1)


def compare(old, new):
    """The entries in which two manifests differ, except time and command."""
    out = {}
    for k in old.keys() | new.keys():
        if k not in ("time", "command") and old.get(k) != new.get(k):
            out[k] = (old.get(k), new.get(k))
    return out
