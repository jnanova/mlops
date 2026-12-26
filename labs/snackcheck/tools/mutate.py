"""Mutation testing, small enough to read (Lecture 33). Each mutant is a copy of the
package with one small change to one function of the target module; a good test suite
fails on (kills) each mutant.

    python3 tools/mutate.py MODULE TEST [TEST ...]
    e.g.  python3 tools/mutate.py src/snackcheck/thresholds.py tests/test_thresholds.py

Changes made: a comparison to its neighbour or its opposite (> to >= and <=, and so on),
'and' to 'or' and back, + to - and back, and a number n to n + 1. Only code inside
functions is changed. Real tools (mutmut, cosmic-ray) use the same idea with more kinds
of change and run much faster.
"""

from __future__ import annotations

import ast
import copy
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

SWAP = {
    ast.Gt: (ast.GtE, ast.LtE),
    ast.GtE: (ast.Gt, ast.Lt),
    ast.Lt: (ast.LtE, ast.GtE),
    ast.LtE: (ast.Lt, ast.Gt),
    ast.Eq: (ast.NotEq,),
    ast.NotEq: (ast.Eq,),
}
SYMBOL = {
    ast.Gt: ">",
    ast.GtE: ">=",
    ast.Lt: "<",
    ast.LtE: "<=",
    ast.Eq: "==",
    ast.NotEq: "!=",
    ast.And: "and",
    ast.Or: "or",
    ast.Add: "+",
    ast.Sub: "-",
}


def sites(tree: ast.Module) -> list[tuple[ast.AST, str]]:
    """The places inside functions that can be changed, with the kind of change."""
    out = []
    for fn in ast.walk(tree):
        if not isinstance(fn, ast.FunctionDef):
            continue
        for node in ast.walk(fn):
            if isinstance(node, ast.Compare) and type(node.ops[0]) in SWAP:
                out.extend(
                    (node, f"cmp:{i}") for i in range(len(SWAP[type(node.ops[0])]))
                )
            elif isinstance(node, ast.BoolOp):
                out.append((node, "bool"))
            elif isinstance(node, ast.BinOp) and isinstance(
                node.op, (ast.Add, ast.Sub)
            ):
                out.append((node, "arith"))
            elif (
                isinstance(node, ast.Constant)
                and type(node.value) in (int, float)
                and not isinstance(node.value, bool)
            ):
                out.append((node, "num"))
    return out


def mutants(source: str):
    """(description, mutated source) for every change."""
    tree = ast.parse(source)
    for k, (_, kind) in enumerate(sites(tree)):
        t2 = copy.deepcopy(tree)
        n2 = [n for n, _ in sites(t2)][k]
        line = n2.lineno
        if kind.startswith("cmp"):
            old = type(n2.ops[0])
            new = SWAP[old][int(kind[4:])]
            n2.ops[0] = new()
            what = f"{SYMBOL[old]} -> {SYMBOL[new]}"
        elif kind == "bool":
            old = type(n2.op)
            n2.op = ast.Or() if old is ast.And else ast.And()
            what = f"{SYMBOL[old]} -> {SYMBOL[type(n2.op)]}"
        elif kind == "arith":
            old = type(n2.op)
            n2.op = ast.Sub() if old is ast.Add else ast.Add()
            what = f"{SYMBOL[old]} -> {SYMBOL[type(n2.op)]}"
        else:
            what = f"{n2.value!r} -> {n2.value + 1!r}"
            n2.value = n2.value + 1
        yield f"line {line}: {what}", ast.unparse(t2)


def run(module: Path, tests: list[str]) -> None:
    root = Path.cwd()
    src = module.read_text(encoding="utf-8")
    killed = total = 0
    survivors = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "src"
        shutil.copytree(root / "src", work)
        target = work / module.relative_to("src")
        env = {
            **os.environ,
            "PYTHONPATH": str(work),
            "PYTHONDONTWRITEBYTECODE": "1",
            # the copy has no data folder: tests that read the data use the real one
            "SNACKCHECK_DATA": os.environ.get(
                "SNACKCHECK_DATA", str(root / "data" / "products.csv")
            ),
        }
        cmd = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]
        cmd += ["-o", "pythonpath=", *tests]
        if subprocess.run(cmd, cwd=root, env=env, capture_output=True).returncode:
            sys.exit("the tests fail on the unchanged code: fix them first")
        for what, mutated in mutants(src):
            target.write_text(mutated, encoding="utf-8")
            r = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True)
            total += 1
            if r.returncode != 0:
                killed += 1
            else:
                survivors.append(what)
        target.write_text(src, encoding="utf-8")
    print(
        f"{total} mutants, {killed} killed, {len(survivors)} survived; "
        f"mutation score {killed / total:.0%}"
    )
    for s in survivors:
        print("  survived:", s)


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):  # stop quietly when a reader such as head has enough
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    run(Path(sys.argv[1]), sys.argv[2:])
