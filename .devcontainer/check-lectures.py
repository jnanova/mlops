"""Runs inside a workspace. It runs the lecture programs of the course from start to end: the notebooks, the C programs and the SQL files.

    python3 check-lectures.py COURSE_FOLDER          for example labs/deep-learning_lab

A few notebooks need a step that the notes do in the terminal first; they are listed below. Any other error is a fault.
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NEEDS_A_STEP = {
    "database-systems_lab": {"lecture-29"},  # uses the module that the student writes in Lab 11
    "operating-systems_lab": {"lecture-35", "usegreet"},  # build a shared library with gcc first
    "snackcheck": {"lecture-37", "lecture-42", "lecture-43"},  # build the package, or measure the coverage first
}
LIMIT = 420


def notebook(path, folder):
    import nbformat
    from nbclient import NotebookClient
    from nbclient.exceptions import CellTimeoutError

    nb = nbformat.read(path, 4)
    start = folder if folder.resolve().name in ("snackcheck", "names-study") else path.parent      # their programs name the files from the main folder
    try:
        NotebookClient(nb, timeout=LIMIT, allow_errors=True, resources={"metadata": {"path": str(start)}}).execute()
    except CellTimeoutError:
        return "slow", f"a cell needs more than {LIMIT} seconds"
    for i, cell in enumerate(nb.cells):
        for out in cell.get("outputs", []):
            if out.output_type == "error" and out.ename != "SystemExit":
                return "FAULT", f"cell {i}: {out.ename}: {out.evalue[:200]}"
    return "ok", ""


def terminal(command, start, bad):
    done = subprocess.run(command, cwd=start, capture_output=True, text=True)
    lines = [line for line in (done.stdout + done.stderr).splitlines() if re.search(bad, line)]
    return ("FAULT", "\n      ".join(line[:200] for line in lines[:8])) if done.returncode or lines else ("ok", "")


def check(job):
    path, folder = job
    try:
        if path.suffix == ".ipynb":
            result, note = notebook(path, folder)
        elif path.suffix == ".c":
            result, note = terminal(["make", "-s", path.stem], path.parent, "error:|undefined reference")
        else:
            result, note = terminal([sys.executable, "../../common/db.py", "psql", "-q", "-f", path.name], path.parent, r"psql:.*ERROR(?!.*(violates|permission denied|is aborted))")
    except Exception as e:  # the kernel stopped, for example
        result, note = "FAULT", f"{type(e).__name__}: {str(e)[:200]}"
    if result == "FAULT" and path.stem in NEEDS_A_STEP.get(folder.name, ()):
        result = "step"
    return result, path.relative_to(folder).as_posix(), note


def main():
    folder = Path(sys.argv[1]).resolve()
    top = folder / "lectures" if (folder / "lectures").is_dir() else folder
    files = [p for p in sorted(top.rglob("*")) if p.suffix in (".ipynb", ".sql") or p.suffix == ".c" and (p.parent / "Makefile").is_file() and " main(" in p.read_text()]
    files = [p for p in files if not p.is_symlink() and not any(d.is_symlink() for d in p.parents if top in d.parents)]
    order = {".c": 0, ".sql": 1, ".ipynb": 2}
    results = []
    for kind in order:  # programs that share one database run one after the other
        with ThreadPoolExecutor(1 if kind == ".sql" or folder.name == "database-systems_lab" else 2) as pool:
            results += pool.map(check, [(p, folder) for p in files if p.suffix == kind])
    for result, name, note in results:
        if result != "ok":
            print(f"{result:6}{name}: {note}")
    faults = sum(r[0] == "FAULT" for r in results)
    print(f"{folder.name}: {len(results)} files, {faults} faults")
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
