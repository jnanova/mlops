"""Prepare one lab in Google Colab, bring back the student's saved work, and keep saving it in Google Drive.

The first cell of every lab notebook runs this file:
    %run /content/.jnanova/colab/start.py <course folder>/<lab folder> [--apt "..."] [--pip "..."] [--extra "..."] [--postgres] [--prepare "..."]
"""
import argparse
import filecmp
import os
import pathlib
import pwd
import re
import shlex
import shutil
import subprocess
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parents[2]      # /content in Colab
REPO = ROOT / ".jnanova"
VENV = ROOT / ".venv"
DRIVE = ROOT / "drive"
os.environ["UV_PYTHON_INSTALL_DIR"] = str(ROOT / ".python")      # a folder that the user student can read as well
EVERY = 15                      # seconds between two saves
LARGEST = 20 * 1024 * 1024      # bytes: larger files are made by the programs of a lab, not by the student
SKIP_FOLDERS = {"__pycache__", ".pytest_cache", ".ipynb_checkpoints", ".venv", ".git"}
SKIP_ENDINGS = {".o", ".d", ".pyc", ".tmp"}


def say(text):
    print(text, flush=True)


def sh(command, **more):
    """Run a command quietly. If it fails, show what it printed and stop."""
    r = subprocess.run(command, shell=isinstance(command, str), text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **more)
    if r.returncode:
        say(r.stdout[-3000:])
        raise SystemExit("The lab could not be prepared. Choose Runtime, then Restart session, and run this cell again.")
    return r.stdout


class Work:
    """The files that the student changed or added, copied between the lab folder and Google Drive."""

    def __init__(self, folder, starter, saved):
        self.folder, self.starter, self.saved = folder, starter, saved
        self.lock = threading.Lock()
        self.warned = False

    @staticmethod
    def files(top):
        for base, folders, names in os.walk(top):
            folders[:] = [f for f in folders if f not in SKIP_FOLDERS]
            for name in names:
                path = pathlib.Path(base, name)
                if path.suffix not in SKIP_ENDINGS and not path.is_symlink():
                    yield path

    @staticmethod
    def built(path):
        """True for a program that the compiler made."""
        with open(path, "rb") as f:
            return f.read(4) == b"\x7fELF"

    def bring_back(self):
        n = 0
        if self.saved.exists():
            for path in self.files(self.saved):
                name = path.relative_to(self.saved)
                to, first = self.folder / name, self.starter / name
                if to.exists() and to.stat().st_mtime > path.stat().st_mtime and not (first.exists() and filecmp.cmp(to, first, shallow=False)):
                    continue        # changed after the last save, for example just before the session was restarted
                to.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, to)
                n += 1
        return n

    def save(self):
        with self.lock:
            for path in self.files(self.folder):
                name = path.relative_to(self.folder)
                first, copy = self.starter / name, self.saved / name
                try:
                    if path.stat().st_size > LARGEST or self.built(path):
                        continue
                    if copy.exists():
                        if filecmp.cmp(path, copy, shallow=False):
                            continue
                    elif first.exists() and filecmp.cmp(path, first, shallow=False):
                        continue
                    copy.parent.mkdir(parents=True, exist_ok=True)
                    part = copy.with_name(copy.name + ".tmp")
                    shutil.copyfile(path, part)
                    os.replace(part, copy)
                except FileNotFoundError:
                    continue        # a program removed the file in the meantime

    def save_or_warn(self, *_):
        try:
            self.save()
            self.warned = False
        except OSError as error:
            if not self.warned:
                self.warned = True
                say(f"WARNING: your work could not be saved in Google Drive ({error}). Run the first cell again.")

    def keep_saving(self):
        stop = threading.Event()

        def loop():
            while not stop.wait(EVERY):
                self.save_or_warn()

        threading.Thread(target=loop, daemon=True).start()
        return stop


def earlier_labs(course, lab_name):
    """The folders of the earlier labs whose programs this lab uses, also through one another, such as s14_heap."""
    found, look = set(), [lab_name]
    while look:
        for path in Work.files(course / look.pop()):
            if path.stat().st_size < LARGEST:
                for name in re.findall(r"\b[ls]\d\d_\w+", path.read_text(encoding="utf-8", errors="ignore")):
                    if name != lab_name and name not in found and (course / name).is_dir():
                        found.add(name)
                        look.append(name)
    return sorted(found)


def listed(names):
    """The names of the folders s04_msort, s14_heap as the words Sessions 4 and 14."""
    numbers = [str(int(name[1:3])) for name in names]
    return ("Session" if names[0][0] == "s" else "Lab") + ("s " if len(names) > 1 else " ") + " and ".join(filter(None, [", ".join(numbers[:-1]), numbers[-1]]))


def connect_drive():
    """Google asks the student for permission. Without it the lab stops here: a fresh copy would look as if the saved work were lost."""
    from google.colab import drive
    home = DRIVE / "MyDrive"
    for again in (False, True):
        try:
            drive.mount(str(DRIVE), force_remount=again)
        except ValueError:          # Google Drive did not answer in time
            if not again:
                say("     Google Drive did not answer. Trying once more.")
            continue
        except Exception:           # the student closed the window, or chose No thanks
            break
        if home.exists():
            return home
    say("\033[1;31mSTOPPED: your Google Drive is not connected, so your saved work cannot be opened.\033[0m")
    say("Files that you saved earlier are still in your Google Drive.")
    say("Run this cell again. In the window that opens, choose Connect to Google Drive, then your account, then Continue.")
    say("If no window opens, allow pop-up windows for colab.research.google.com in your browser.")
    raise SystemExit("Not connected to Google Drive")


def manual_pages():
    """A small machine leaves out the manual pages, and a message stands in the place of the command man. Both come back here."""
    pathlib.Path("/etc/dpkg/dpkg.cfg.d/excludes").unlink(missing_ok=True)
    if sh(["dpkg-divert", "--truename", "/usr/bin/man"]).strip() == "/usr/bin/man.REAL":
        pathlib.Path("/usr/bin/man").unlink(missing_ok=True)
        sh(["dpkg-divert", "--quiet", "--remove", "--rename", "/usr/bin/man"])


def packages(apt, postgres):
    os.environ["DEBIAN_FRONTEND"] = "noninteractive"
    if "man-db" in apt.split():
        manual_pages()
    missing = [p for p in apt.split() if subprocess.run(["dpkg", "-s", p], capture_output=True).returncode]
    if postgres and not pathlib.Path("/usr/lib/postgresql/18/bin/initdb").exists():
        sh("apt-get -qq update && apt-get -qq install -y --no-install-recommends postgresql-common ca-certificates")
        sh("mkdir -p /etc/postgresql-common && echo 'create_main_cluster = false' >> /etc/postgresql-common/createcluster.conf")
        sh("/usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y")
        missing += ["postgresql-18", "postgresql-18-pgvector"]
    if missing:
        sh("apt-get -qq update && apt-get -qq install -y --no-install-recommends " + " ".join(missing))


def python_packages(course, pip):
    """The versions that the lab was tested with, in a folder of their own, so that Colab's packages stay as they are."""
    if not shutil.which("uv"):
        sh([sys.executable, "-m", "pip", "install", "-q", "uv"])
    if not VENV.exists():
        sh(["uv", "venv", "-q", "--python", "3.13", str(VENV)])
    wanted = pip.split()
    if (course / "requirements.txt").exists():
        wanted += ["-r", str(course / "requirements.txt")]
    if wanted:
        # The CPU build of PyTorch is enough for every lab, and it is much smaller
        cpu = ["--torch-backend", "cpu"]
        sh(["uv", "pip", "install", "-q", *cpu, "--python", str(VENV / "bin/python"), *wanted])


def student_account(course):
    """PostgreSQL refuses to run for the administrator, and in Colab everyone is one. So its programs run as the user student.

    Returns the settings that the programs of the lab need."""
    try:
        pwd.getpwnam("student")
    except KeyError:
        sh(["useradd", "-m", "student"])
    (course / "run").mkdir(mode=0o700, exist_ok=True)      # the folder of the server's log and socket file
    sh(["chown", "-R", "student", str(course)])
    programs = pathlib.Path("/usr/lib/postgresql/18/bin")
    folder = ROOT / ".postgres"
    folder.mkdir(exist_ok=True)
    for program in programs.iterdir():
        script = folder / program.name
        script.write_text(f'#!/bin/sh\nexec runuser -u student -- {program} "$@"\n')
        script.chmod(0o755)
    return {"PG_BIN": str(folder), "LOGNAME": "student", "PGUSER": "student"}


def terminal(settings, folder, *first):
    """The Terminal of Colab starts in the folder of the lab, with the same programs as the cells."""
    lines = [*first] + [f"export {name}={shlex.quote(value)}" for name, value in settings.items()]
    # The Terminal opens in one of these folders. A shell that the student starts later stays where it is
    bash_starts_with(lines + [f"case $PWD in / | {ROOT} | ~) cd {shlex.quote(str(folder))} ;; esac"])


def bash_starts_with(lines):
    (ROOT / ".jnanova-env").write_text("\n".join(lines) + "\n")
    rc = pathlib.Path("/etc/bash.bashrc")
    line = f"[ -f {ROOT}/.jnanova-env ] && . {ROOT}/.jnanova-env\n"
    if line not in rc.read_text():
        with open(rc, "a") as f:
            f.write(line)


def watch(shell, work):
    """Save after every cell and every few seconds. Returns what turns this off again."""
    stop = work.keep_saving()
    shell.events.register("post_run_cell", work.save_or_warn)
    shell.user_ns["_jnanova"] = {"work": work, "stop": stop, "hook": work.save_or_warn}


def unwatch(shell):
    old = shell.user_ns.pop("_jnanova", None)
    if old:
        old["stop"].set()
        shell.events.unregister("post_run_cell", old["hook"])
        old["work"].save_or_warn()
    return old


def main():
    p = argparse.ArgumentParser()
    p.add_argument("lab")
    p.add_argument("--apt", default="")
    p.add_argument("--pip", default="")
    p.add_argument("--extra", default="", help="other folders of the repository that the lab reads")
    p.add_argument("--prepare", default="")
    p.add_argument("--postgres", action="store_true")
    a = p.parse_args()

    shell = get_ipython()       # noqa: F821  (%run gives the program the notebook's own names)
    course_name, _, lab_name = a.lab.partition("/")      # the last session of some courses uses the whole folder
    course, lab = ROOT / course_name, ROOT / a.lab
    starter = REPO / "labs" / course_name
    old = unwatch(shell)
    again = old is not None and old["work"].folder == lab

    say("1/4  Connecting to your Google Drive. If a window opens, choose Connect to Google Drive, your account, and Continue.")
    home = connect_drive()

    say("2/4  Getting the files of the lab")
    if not course.exists():
        shutil.copytree(starter, course, symlinks=True, ignore=shutil.ignore_patterns("lectures"))
        for name in a.extra.split():
            shutil.copytree(REPO / "labs" / name, ROOT / name, symlinks=True)
        home_link = pathlib.Path.home() / course_name
        if not home_link.exists():
            home_link.symlink_to(course)      # the lab sheets use ~/<course folder>
    saved = home / "Jnanova" / course_name / lab_name
    work = Work(lab, starter / lab_name, saved)
    count = work.bring_back() if not again else 0
    earlier = {True: [], False: []}      # the earlier labs whose programs this one uses: saved, and not saved yet
    for name in earlier_labs(course, lab_name) if lab_name else []:
        earlier[Work(course / name, starter / name, saved.parent / name).bring_back() > 0].append(name)

    say("3/4  Installing what the lab needs. This can take a few minutes.")
    packages(a.apt, a.postgres)
    python_packages(course, a.pip)
    path = [str(VENV / "bin")]
    if (REPO / "colab/network").exists() and a.lab.startswith("computer-networks"):
        path.append(str(REPO / "colab"))
    now = os.environ["PATH"].split(":")
    settings = {"PATH": ":".join(path + [x for x in now if x not in path]), "PYTHONPATH": str(course / "common"),
                "VIRTUAL_ENV": str(VENV), "MPLBACKEND": "Agg"}      # the programs of a lab save their figures as files
    if a.postgres:
        settings.update(student_account(course))
    os.environ.update(settings)
    terminal(settings, lab)
    os.chdir(lab)
    if a.prepare:
        sh(a.prepare)

    saved.mkdir(parents=True, exist_ok=True)
    watch(shell, work)
    say("4/4  Ready. " + ("" if again else f"Your saved work is back ({count} files)." if count else "This is a fresh copy of the lab: there is no saved work yet."))
    if earlier[True]:
        say(f"     This lab also uses your programs of {listed(earlier[True])}. They are back too.")
    if earlier[False]:
        say(f"     This lab also uses your programs of {listed(earlier[False])}, and none are saved yet. Do {listed(earlier[False])} first.")
    say(f"     Your work is saved by itself in Google Drive, in the folder Jnanova/{a.lab}.")
    if not again:
        say("     Is a file still open at the right side from before? Close it, and open it again below. The last save always counts.")


if __name__ == "__main__":
    main()
