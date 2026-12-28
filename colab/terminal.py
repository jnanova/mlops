"""Prepare a course whose labs work in the Terminal of Colab: MLOps, and Computing Tools for AI.

The labs of such a course continue in the same folders. They are saved as one archive in Google Drive, with their Git history.
    %run /content/.jnanova/colab/terminal.py mlops 5 [--fresh]
"""
import argparse
import datetime
import hashlib
import io
import os
import pathlib
import pwd
import shutil
import subprocess
import tarfile

import start
from start import REPO, ROOT, Work, connect_drive, say, sh

HOME = pathlib.Path.home()
LAST = 15       # the last lab of MLOps
SKIP = {".venv", ".cache", "__pycache__", ".pytest_cache", ".ipynb_checkpoints", "course-data.zip"}      # each can be made again

# Computing Tools for AI: the student works as an ordinary user, as in the notes, and logs in to the server "aiserver" on the same machine
STUDENT = pathlib.Path("/home/student")
SERVER = ["home/s27ai014", "etc/ssh/aiserver"]
TOOLS = pathlib.Path("/opt/jupyter")
TOOLS_APT = ("git make gcc nano vim tmux rsync openssh-client openssh-server openssl file tree bc zip unzip jq dos2unix procps "
             "man-db manpages locales")
TEX_APT = ("pandoc texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended lmodern cm-super latexmk "      # from Session 20 on
           "poppler-utils")
TOOLS_PIP = "pip jupyterlab==4.6.6 nbconvert==7.17.2 ipykernel==7.4.0 nbstripout numpy==2.5.3 pandas matplotlib==3.11.2"       # as in the notes
# The Terminal of Colab runs in tmux, where Ctrl+B and then C opens a second terminal. Should that change, this line starts tmux
TMUX = '[ "$(id -u)" != 0 ] || [ -n "${TMUX:-}${JNANOVA:-}" ] || ! command -v tmux > /dev/null || { tmux new && exit; }'
TERMINAL = f"""\
{TMUX}
if [ "$(id -u)" = 0 ] && [ -z "${{JNANOVA:-}}" ]; then
    if su - student -c true 2> /dev/null; then
        chown student "$(tty)"
        exec su - student --session-command "exec bash"
    fi
    export HOME={STUDENT}       # su is refused: the administrator works in the same home folder
    cd
fi
if [ "$HOME" = {STUDENT} ] && [ -z "${{JNANOVA:-}}" ]; then
    export JNANOVA=1 PATH={TOOLS}/bin:$PATH LANG=en_IN.UTF-8
    export SSH_AUTH_SOCK=/tmp/ssh-agent-student       # one agent for all windows, as on a desktop
    ssh-add -l > /dev/null 2>&1
    [ $? -lt 2 ] || {{ rm -f $SSH_AUTH_SOCK; ssh-agent -a $SSH_AUTH_SOCK > /dev/null; }}
    umask 022
    [ ! -d ~/course ] || cd ~/course
fi"""


class Archive(Work):
    """The same work as start.Work, for whole folders, in one archive."""

    def __init__(self, saved, folder, names, owner=None, also=()):
        super().__init__(folder, None, saved)
        self.names, self.owner, self.also = names, owner, also
        self.last = None

    def paths(self):
        """Everything to save: each folder before the files in it."""
        for name in self.names:
            top = self.folder / name
            if name and top.exists():
                yield top
            for base, folders, files in os.walk(top):
                folders[:] = sorted(set(folders) - SKIP)
                yield from (pathlib.Path(base, n) for n in folders + sorted(set(files) - SKIP))

    def state(self):
        h = hashlib.sha256()
        for path in self.paths():
            try:
                s = path.lstat()
                if self.owner and s.st_uid == 0:        # made in the editor of Colab, which works as the administrator
                    os.chown(path, self.owner.pw_uid, self.owner.pw_gid, follow_symlinks=False)
            except FileNotFoundError:
                continue
            h.update(f"{path}|{s.st_size}|{s.st_mtime_ns}|{s.st_mode}\n".encode(errors="surrogateescape"))
        return h.hexdigest()

    def bring_back(self, *names):
        """Everything that is saved, or only the files with these names."""
        if not self.saved.exists():
            return False
        with tarfile.open(self.saved) as t:
            wanted = [m for m in t if m.name in names] if names else None
            t.extractall(self.folder, wanted, filter="fully_trusted")       # the student's own files, with their own permissions
        return True

    def pack(self):
        first = self.folder / self.names[0]
        if not first.exists() or not any(first.iterdir()):
            return
        now = self.state()
        if now == self.last:
            return
        local = ROOT / f".{self.saved.name}"
        with tarfile.open(local, "w:gz", compresslevel=3) as t:
            for path in self.paths():
                try:
                    info = t.gettarinfo(path, str(path.relative_to(self.folder)))
                    data = path.read_bytes() if info and info.isreg() else b""
                except FileNotFoundError:
                    continue        # a program removed it in the meantime
                if info:
                    info.size = len(data)
                    t.addfile(info, io.BytesIO(data))
        self.saved.parent.mkdir(parents=True, exist_ok=True)
        part = self.saved.with_name("saving.tmp")
        shutil.copyfile(local, part)
        os.replace(part, self.saved)
        self.last = now

    def save(self):
        with self.lock:
            for archive in (self, *self.also):
                archive.pack()


def python312():
    """The Python of the labs, with venv, wherever Colab keeps its own."""
    sh("command -v uv > /dev/null || pip install -q uv")
    sh(["uv", "python", "install", "-q", "3.12"])
    found = sh(["uv", "python", "find", "--managed-python", "3.12"]).split()[-1]       # after any warning
    folder = ROOT / ".bin"
    folder.mkdir(exist_ok=True)
    for name in ("python3", "python3.12"):
        link = folder / name
        link.unlink(missing_ok=True)
        link.symlink_to(found)
    return str(folder)


def link(name, to):
    """The Files panel of Colab shows /content. So the student's folder gets a link there."""
    if not (ROOT / name).exists():
        (ROOT / name).unlink(missing_ok=True)
        (ROOT / name).symlink_to(to)


def mlops(saved, lab, again, path):
    """The project of the course, in ~/mlops/credit-default-mlops. Returns what is saved, if it came back, and where to begin."""
    folder = HOME / "mlops/credit-default-mlops"
    folder.parent.mkdir(parents=True, exist_ok=True)
    work = Archive(saved, HOME, ["mlops/credit-default-mlops", ".gitconfig"])
    if folder.exists() and not again and work.saved.exists():
        shutil.move(folder, ROOT / f"earlier-{datetime.datetime.now():%H%M%S}")
    back = not again and work.bring_back()
    if back and (folder / "requirements-lock.txt").exists() and not (folder / ".venv").exists():
        sh(f"cd {folder} && python3 -m venv .venv && .venv/bin/pip install -q -r requirements-lock.txt")
    if not folder.exists():
        sh(["bash", str(REPO / ".devcontainer/mlops-lab.sh")], env=dict(os.environ, MLOPS_LAB=str(lab)))
    if lab == LAST:
        shutil.copytree(REPO / f"week-{LAST}", folder.parent / f"programs/week-{LAST}", dirs_exist_ok=True)
        if not (HOME / ".gitconfig").exists():
            Archive(saved.with_name("saved.tar.gz"), HOME, []).bring_back(".gitconfig")       # the name that the student gave to Git in Lab 1
    link("mlops", folder.parent)
    begin = folder if folder.exists() else folder.parent
    start.terminal({"PATH": path, "MPLBACKEND": "Agg", "PYTHONPATH": "", "MLFLOW_DISABLE_TELEMETRY": "true"}, begin, TMUX)
    return work, back, begin


def git_name():
    """What to type when Git does not know the student yet, for example in a lab that starts from our copy."""
    if subprocess.run(["git", "config", "--global", "user.name"], capture_output=True).returncode:
        say("     Git does not know your name yet. Type these two commands in the Terminal, with your own name and address (Lab 1, D.2):")
        say('       git config --global user.name "Asha Kumar"\n       git config --global user.email "asha.kumar@example.com"')


def computing_tools(saved, lab, again, path):
    """The home folder of the user student, with ~/course, and the account on aiserver. Returns the same as mlops()."""
    if not (TOOLS / "bin/jupyter").exists():
        sh(["bash", str(REPO / ".devcontainer/lab-setup.sh")], env=dict(os.environ, LAB_APT=TOOLS_APT, LAB_ONLY_APT="1"))
        sh("locale-gen en_IN.UTF-8 && update-locale LANG=en_IN.UTF-8")
        sh(["uv", "venv", "-q", "--python", "3.12", str(TOOLS)])
        sh(["uv", "pip", "install", "-q", "--compile-bytecode", "--python", str(TOOLS / "bin/python"), *TOOLS_PIP.split()])
    if lab >= 20 and not shutil.which("latexmk"):
        start.packages(TEX_APT, False)
    try:
        user = pwd.getpwnam("student")
    except KeyError:
        sh(["useradd", "-m", "-u", "30033", "-s", "/bin/bash", "student"])      # the number that the notes show
        user = pwd.getpwnam("student")
    server = Archive(saved.with_name("server.tar.gz"), pathlib.Path("/"), SERVER)
    work = Archive(saved, STUDENT, [""], user, [server])
    back = not again and work.bring_back()
    if not again:
        server.bring_back()
        shutil.copy(REPO / "labs/computing-tools-for-ai_practice/course-data.zip", STUDENT)
        if lab > 1 and not (STUDENT / "course").exists():       # Session 1 makes this folder
            sh(f"mkdir {STUDENT}/course && unzip -q {STUDENT}/course-data.zip -d {STUDENT}/course && mv {STUDENT}/course/course-data {STUDENT}/course/data")
    if lab >= 9 or (STUDENT / "aiserver-slip.txt").exists():        # Session 9 is the first one that uses the server
        sh(["bash", str(REPO / ".devcontainer/practice-server.sh")], env=dict(os.environ, HOME=str(STUDENT), LAB_PYTHON=str(TOOLS / "bin")))
    sh(["chown", "-R", "student:student", str(STUDENT)])
    link("home", STUDENT)
    start.bash_starts_with(TERMINAL.splitlines())
    return work, back, STUDENT / "course" if (STUDENT / "course").exists() else STUDENT


def main():
    p = argparse.ArgumentParser()
    p.add_argument("course", choices=["mlops", "computing-tools-for-ai"])
    p.add_argument("lab", type=int)
    p.add_argument("--fresh", action="store_true")
    a = p.parse_args()
    shell = get_ipython()       # noqa: F821
    start.unwatch(shell)
    ready = ROOT / f".{a.course}-ready"       # this machine already has the student's own folder, for example after a restart of the session
    again = ready.exists() and not a.fresh

    say("1/4  Connecting to your Google Drive. If a window opens, choose Connect to Google Drive, your account, and Continue.")
    store = connect_drive() / "Jnanova" / a.course
    # Labs 7 to 14 have another workspace, so the last lab of MLOps begins with our copy of the project and is saved beside Labs 1 to 6
    name = f"lab-{LAST}" if a.course == "mlops" and a.lab == LAST else "saved"
    saved = store / f"{name}.tar.gz"
    if a.fresh and saved.exists():
        kept = store / f"{name}-until-{datetime.datetime.now():%Y-%m-%d-%H%M%S}.tar.gz"
        os.replace(saved, kept)
        say(f"     Your earlier work is kept in Google Drive as {kept.name}.")
    if a.fresh and (HOME / "mlops/credit-default-mlops").exists():
        shutil.move(HOME / "mlops/credit-default-mlops", ROOT / f"earlier-{datetime.datetime.now():%H%M%S}")

    say("2/4  Installing what the lab needs. This can take a few minutes.")
    bin_folder = python312()
    env = {"PATH": ":".join([bin_folder] + [x for x in os.environ["PATH"].split(":") if x != bin_folder]),
           "DEBIAN_FRONTEND": "noninteractive", "MPLBACKEND": "Agg", "PYTHONPATH": ""}      # not the modules of Colab
    os.environ.update(env)
    start.packages("sudo git nano curl unzip tmux", False)

    say("3/4  Getting the files of the lab")
    work, back, begin = (mlops if a.course == "mlops" else computing_tools)(saved, a.lab, again, env["PATH"])
    os.chdir(begin)
    ready.touch()
    start.watch(shell, work)
    say("4/4  Ready. " + ("Your saved work is back." if back else "" if again else "This is the starting point of the lab: there is no saved work yet."))
    say(f"     Your work is saved by itself in Google Drive, in the folder Jnanova/{a.course}.")
    if a.course == "mlops" and a.lab > 1:
        git_name()
    say("     Now open the Terminal: the button is at the bottom of the page. If it was open before, type bash in it and press Enter.")


if __name__ == "__main__":
    main()
