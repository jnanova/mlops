"""Checks the form of a mini-project. Run:  python3 check_project.py FOLDER

It looks at the things that a program can see: the README, the modules, the tests, the paths. It cannot see whether the
question is a good one or the answer right. The last line says READY when every point is fulfilled."""
import argparse
import ast
import re
import subprocess
import sys
from pathlib import Path

SECTIONS = ["Question", "Data", "How to run", "Results", "Limits", "Help received"]
LEFT_OUT = {"__pycache__", ".venv", "venv", ".git", ".pytest_cache"}
MAX_BYTES = 5_000_000


def files_of(folder):
    """All files of the project, without environments, caches and the history of Git."""
    return [p for p in sorted(folder.rglob("*")) if p.is_file() and not LEFT_OUT & set(p.relative_to(folder).parts)]


def check_readme(folder):
    path = folder / "README.md"
    if not path.exists():
        return "there is no README.md"
    parts = re.split(r"^#+ *(.+?) *$", path.read_text(encoding="utf-8"), flags=re.MULTILINE)
    text = {parts[k].lower(): parts[k + 1].strip() for k in range(1, len(parts) - 1, 2)}
    missing = [s for s in SECTIONS if s.lower() not in text]
    if missing:
        return "the README has no section " + ", ".join(missing)
    empty = [s for s in SECTIONS if text[s.lower()] == "" or "TODO" in text[s.lower()]]
    if empty:
        return "to be written: " + ", ".join(empty)
    return None


def check_modules(modules):
    if len(modules) < 2:
        return f"modules besides the tests: {len(modules)}, but at least 2 are needed"
    bare = []
    for path, tree in modules.items():
        if ast.get_docstring(tree) is None:
            bare.append(path.name)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                if ast.get_docstring(node) is None:
                    bare.append(f"{path.name}: {node.name}")
    return "no docstring in " + ", ".join(bare) if bare else None


def check_main(modules):
    if any('__name__ == "__main__"' in p.read_text(encoding="utf-8").replace("'", '"') for p in modules):
        return None
    return 'no program has the block if __name__ == "__main__":'


def check_tests(folder, tests):
    n = sum(isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
            for tree in tests.values() for node in ast.walk(tree))
    if n < 5:
        return f"test functions: {n}, but at least 5 are needed"
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=folder,
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
    except subprocess.TimeoutExpired:
        return "the tests did not finish within 120 seconds"
    if p.returncode != 0:
        last = (p.stdout.strip() or p.stderr.strip() or "no output").splitlines()[-1]
        return "the tests do not all pass: " + last
    return None


def check_requirements(folder, modules):
    own = {p.stem for p in modules} | {p.name for p in folder.iterdir() if p.is_dir()}
    used = set()
    for tree in modules.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                used |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                used.add(node.module.split(".")[0])
    used -= own | set(sys.stdlib_module_names)
    path = folder / "requirements.txt"
    named = set(re.findall(r"^[A-Za-z0-9_-]+", path.read_text(encoding="utf-8"), re.MULTILINE)) if path.exists() else set()
    missing = sorted(used - {n.lower().replace("-", "_") for n in named} - named)
    return "requirements.txt does not name " + ", ".join(missing) if missing else None


def check_paths(modules):
    found = [p.name for p in modules if re.search(r"""["'](/home/|/Users/|[A-Za-z]:[\\/])""", p.read_text(encoding="utf-8"))]
    return "a path that exists on one computer only, in " + ", ".join(found) if found else None


def check_size(folder):
    large = [p.name for p in files_of(folder) if p.stat().st_size > MAX_BYTES]
    return "larger than 5 MB: " + ", ".join(large) if large else None


def main():
    """Reads the folder from the command line, runs the checks and prints one line for each."""
    parser = argparse.ArgumentParser(description="Checks the form of a mini-project.")
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    if not folder.is_dir():
        sys.exit(f"there is no folder {folder}")
    trees = {}
    for path in files_of(folder):
        if path.suffix == ".py":
            try:
                trees[path] = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError as error:
                sys.exit(f"{path.name}, line {error.lineno}: {error.msg}")
    tests = {p: t for p, t in trees.items() if p.name.startswith("test_") or p.name.endswith("_test.py")}
    modules = {p: t for p, t in trees.items() if p not in tests and p.name != "conftest.py"}
    points = [("README with six sections", check_readme(folder)),
              ("two or more modules, all with docstrings", check_modules(modules)),
              ("a program that starts the project", check_main(modules)),
              ("five or more tests, all passing", check_tests(folder, tests)),
              ("requirements.txt", check_requirements(folder, trees)),
              ("paths that work on every computer", check_paths(modules)),
              ("no file above 5 MB", check_size(folder))]
    for name, problem in points:
        print(f"ok     {name}" if problem is None else f"TO DO  {name}\n         {problem}")
    left = sum(problem is not None for _, problem in points)
    print("READY" if left == 0 else f"NOT READY: {left} of {len(points)} points to do")
    sys.exit(0 if left == 0 else 1)


if __name__ == "__main__":
    main()
