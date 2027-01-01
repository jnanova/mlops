#!/usr/bin/env python3
"""Run the notebooks of one course as Colab does, with a folder in place of Google Drive.

    python3 colab/run_all.py COURSE [LAB ...]
    python3 colab/run_all.py COURSE lectures

For each lab: the start cell must end with "Ready", the files to write must be there, and the test cell must either name the
first step that is not written yet or pass. Then a student's change must come back in a fresh copy of the lab.
"""
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time

import nbformat
from nbclient import NotebookClient

HERE = pathlib.Path(__file__).resolve().parent
NEEDS_A_STEP = {"database-systems": {"lecture-29"}}       # its program uses the file that the student writes in Lab 11
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")          # the notebooks take their files from main; a test takes them from its branch
LOADED = "import numpy, pandas"
TESTS = ["!make -s test", "!make -s sim", "!python3 check.py", "!./check", "#@title Check your project"]       # the cell that tests a lab
STUB = {
    "google/__init__.py": "",
    "google/colab/__init__.py": "from . import drive, files, output\n",
    "google/colab/drive.py": "import os\ndef mount(p, **k):\n    if os.environ.get('NO_DRIVE'):\n        raise ValueError('mount failed')\n    os.makedirs(p + '/MyDrive', exist_ok=True)\n",
    "google/colab/files.py": "import os\ndef view(name):\n    print('FOUND' if os.path.exists(name) else 'MISSING', name)\n",
    "google/colab/output.py": "import urllib.request\ndef eval_js(js):\n    return 'https://example.org/'\ndef serve_kernel_port_as_iframe(port, path='/', **k):\n"
                              "    print('PAGE', urllib.request.urlopen(f'http://127.0.0.1:{port}{path}').status)\n",
}


def run(path, root, only=None):
    """The output of each code cell, by its first line."""
    nb = nbformat.read(path, 4)
    for cell in nb.cells:
        cell.source = cell.source.replace("/content", str(root)).replace("-b main ", f"-b {BRANCH} ")
    client = NotebookClient(nb, timeout=1500, kernel_name="python3", allow_errors=True, resources={"metadata": {"path": str(root)}})
    outputs = {}
    with client.setup_kernel():
        for i, cell in enumerate(nb.cells):
            first = cell.source.split("\n")[0]
            if cell.cell_type == "code" and (only is None or first in only):
                client.execute_cell(cell, i)
                outputs[first] = "".join(o.get("text", "") or "\n".join(o.get("traceback", [])) for o in cell.outputs)
    return outputs


def lectures(course):
    """Run every program of the lectures, each notebook on its own."""
    bad = 0
    work = pathlib.Path(tempfile.mkdtemp(prefix="l", dir="/tmp"))
    work.chmod(0o755)
    for path in sorted((HERE / course).glob("*.ipynb")):
        nb = nbformat.read(path, 4)
        if not re.search("colab/(lecture|demo).py", nb.cells[1].source):
            continue
        for cell in nb.cells:
            cell.source = cell.source.replace("/content", str(work)).replace("-b main ", f"-b {BRANCH} ")
            if cell.source.startswith("!swipl"):
                cell.source += " < /dev/null"        # in Colab, a person types the queries
        nb.cells[1].source = LOADED + "\n" + nb.cells[1].source       # Colab may have loaded these before the start cell
        t = time.time()
        client = NotebookClient(nb, timeout=900, kernel_name="python3", allow_errors=True, resources={"metadata": {"path": str(work)}})
        client.execute()
        wrong = [o for c in nb.cells if c.cell_type == "code"
                 for o in c.outputs if o.output_type == "error" and (o.ename != "SystemExit" or "could not be prepared" in o.evalue)]
        text = "".join(o.get("text", "") for c in nb.cells if c.cell_type == "code" and c.source.startswith("!") for o in c.outputs)
        text = re.sub(r"Traceback(?:(?!Traceback)[\s\S])*?__pyx_unpickle_CyHalfBinomialLoss", "", text)     # MLOps T9 shows this error
        failed = re.findall(r"^.*(?:Traceback|(?<!runtime )error:|undefined reference|command not found|No rule to make|Error in ).*$|^psql:.*ERROR(?!.*(?:violates|permission denied|is aborted)).*$", text, re.M)
        wrong += [nbformat.from_dict({"ename": "program", "evalue": line}) for line in failed[:4]]
        step = path.stem in NEEDS_A_STEP.get(course, ())
        bad += bool(wrong) and not step
        print(f"{'step' if wrong and step else 'FAIL' if wrong else 'ok  '} {path.stem} {time.time() - t:.0f}s", *(f"{o.ename}: {o.evalue[:300]}" for o in wrong), flush=True)
    sys.exit(1 if bad else 0)


# The labs of these courses go on in one folder of the home folder
FOLDERS = {"mlops": pathlib.Path.home() / "mlops/credit-default-mlops", "computing-tools-for-ai": pathlib.Path("/home/student/course")}


def new_machine(course, name, work, root):
    """The next lab starts without the student's folder and without saved work."""
    if FOLDERS[course].exists():
        shutil.move(FOLDERS[course], work / f"before-{name}")
    for path in [*(root / "drive/MyDrive/Jnanova" / course).glob("*.tar.gz"), root / f".{course}-ready"]:
        path.unlink(missing_ok=True)


def terminal_course(notebooks, work, root):
    """A change must come back in a new home folder."""
    course = notebooks[0].parent.name
    folder = FOLDERS[course]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "my-note.txt").write_text("mine")
    path = notebooks[-1]
    run(path, root, ["#@title Start the lab"])
    shutil.move(folder, work / "away")
    (root / f".{course}-ready").unlink()        # as on a new machine
    out = run(path, root, ["#@title Start the lab"])["#@title Start the lab"]
    back = "saved work is back" in out and (folder / "my-note.txt").exists()
    print("ok   the change came back" if back else "FAIL the change did not come back\n" + out[-1500:])
    if (folder / "tests/test_model.py").exists():
        tests = subprocess.run([folder / ".venv/bin/python", "-m", "pytest", "-q", "--tb=short"], cwd=folder,
                               env={k: v for k, v in os.environ.items() if k != "PYTHONPATH"}, capture_output=True, text=True)
        print("ok   tests of the project" if tests.returncode == 0 else "FAIL tests of the project", tests.stdout[-1500:])
        back = back and tests.returncode == 0
    return 0 if back else 1


def main():
    course, wanted = sys.argv[1], sys.argv[2:]
    if wanted == ["lectures"]:
        lectures(course)
    work = pathlib.Path(tempfile.mkdtemp(prefix="c", dir="/tmp"))
    work.chmod(0o755)
    for name, text in STUB.items():
        (work / "stub" / name).parent.mkdir(parents=True, exist_ok=True)
        (work / "stub" / name).write_text(text)
    os.environ["PYTHONPATH"] = str(work / "stub")
    root = work / "r"
    root.mkdir()
    bad = 0
    notebooks = [p for p in sorted((HERE / course).glob("*.ipynb")) if not re.search("colab/(lecture|demo).py", p.read_text()) and (not wanted or p.stem in wanted)]
    # Without Google Drive the lab stops, and it shows no fresh copy in place of the saved work
    os.environ["NO_DRIVE"] = "1"
    out = run(notebooks[0], root, ["#@title Start the lab", "#@title Open the files"])
    del os.environ["NO_DRIVE"]
    stops = "STOPPED" in out["#@title Start the lab"] and "4/4  Ready" not in out["#@title Start the lab"] and "FOUND" not in out.get("#@title Open the files", "")
    print("ok   stops without Google Drive" if stops else f"FAIL goes on without Google Drive {out}", flush=True)
    bad += not stops
    for path in notebooks:
        t = time.time()
        if course in FOLDERS:
            new_machine(course, path.stem, work, root)
        out = run(path, root, ["#@title Start the lab", "#@title Open the files", *TESTS, "#@title See your page", "#@title See the page", "#@title See your pictures", "#@title Open your notes"])
        start, files = out["#@title Start the lab"], out.get("#@title Open the files", "") + out.get("#@title Open your notes", "FOUND notes.md")
        test = next((out[t] for t in TESTS if t in out), None)
        # Some labs show an unwritten step as a failed check or a failed call, and two begin with "make fetch" by the student
        step = re.search(r"TODO \d+\.\d+|still to write: steps? \d+\.\d+|NOT READY|CHECK failed|checks? FAILED|invalid configuration argument|CU\w+_STATUS_BAD_PARAM|run make fetch", test or "")
        ok = "4/4  Ready. " in start and "Error" not in start and "MISSING" not in files and "FOUND notes.md" in files and (test is None or step or "passed" in test)
        page = out.get("#@title See your page", "PAGE 200") + out.get("#@title See the page", "Nothing answers")      # no program runs yet in the Terminal
        page += out.get("#@title See your pictures", "")
        ok = ok and "PAGE 200" in page and "Nothing answers" in page and "Traceback" not in page
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {path.stem} {time.time() - t:.0f}s  {step[0] if step else (test or 'no tests')[-60:].strip()!r}", flush=True)
        if not ok:
            print(start[-1500:], files, (test or "")[-1500:], page[-1500:], sep="\n----\n", flush=True)
    if course in FOLDERS:
        sys.exit(terminal_course(notebooks, work, root) or bad)
    # A change comes back on another machine
    path = next(p for p in notebooks if "Open the files" in p.read_text())
    source = "\n".join(cell.source for cell in nbformat.read(path, 4).cells)
    lab = re.search(r"start\.py (\S+)", source)[1]
    name = re.search(r'files\.view\("([^"]+)', source)[1]
    text = (root / lab / name).read_text() + "\n\n"
    saved = root / "drive/MyDrive/Jnanova" / lab
    saved.mkdir(parents=True, exist_ok=True)
    (root / lab / name).write_text(text)
    (root / lab / "notes.md").write_text("mine")
    run(path, root, ["#@title Start the lab"])      # brings back what is saved, then saves the change when the cell ends
    second = work / "s"
    second.mkdir()
    shutil.copytree(root / "drive", second / "drive")
    shutil.copytree(root / ".venv", second / ".venv", symlinks=True)
    run(path, second, ["#@title Start the lab"])
    back = (second / lab / name).read_text() == text and (second / lab / "notes.md").read_text() == "mine"
    print("ok   the change came back" if back else "FAIL the change did not come back")
    sys.exit(1 if bad or not back else 0)


main()
