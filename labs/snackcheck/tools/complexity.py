"""Cyclomatic complexity of each function of a Python file (Lectures 22 and 31).

    python3 tools/complexity.py FILE ...

The complexity of a function is 1 + the number of decisions in it: each if, elif, for,
while, except, case, conditional expression, comprehension 'if', and each extra
'and'/'or' in a condition. It is the number of independent paths through the function,
and so the number of tests that basis-path testing asks for (Lecture 31); branch
coverage can sometimes be reached with fewer.
"""

from __future__ import annotations

import ast
import sys

DECISIONS = (
    ast.If,
    ast.For,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
    ast.comprehension,
    ast.match_case,
    ast.AsyncFor,
)


def complexity(fn: ast.AST) -> int:
    n = 1
    for node in ast.walk(fn):
        if isinstance(node, DECISIONS):
            n += 1 + (len(node.ifs) if isinstance(node, ast.comprehension) else 0)
            if isinstance(node, ast.comprehension):
                n -= 1  # a comprehension's loop is not a decision
        elif isinstance(node, ast.BoolOp):
            n += len(node.values) - 1
    return n


def report(path: str) -> list[tuple[str, int, int]]:
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    out = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append((node.name, node.lineno, complexity(node)))
    return sorted(out, key=lambda t: t[1])


if __name__ == "__main__":
    for p in sys.argv[1:]:
        for name, line, c in report(p):
            print(f"{p}:{line} {name} {c}")
