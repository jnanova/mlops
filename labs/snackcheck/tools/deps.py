"""The import graph of the modules of a package, with the fan-in, fan-out and
instability of each module and any cycles (Lecture 15).

    python3 tools/deps.py [PACKAGE_DIR]          default: src/snackcheck

Fan-in (Ca) counts the modules that import a module; fan-out (Ce) the modules it
imports; instability I = Ce / (Ca + Ce) is 0 for a module that only others depend on (it
is hard to change safely) and 1 for one that depends on others but that nothing depends
on.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path


def graph(pkg: Path) -> dict[str, set[str]]:
    name = pkg.name
    mods = {p.stem for p in pkg.glob("*.py") if p.stem not in ("__init__", "__main__")}
    g: dict[str, set[str]] = {m: set() for m in sorted(mods)}
    for m in mods:
        tree = ast.parse((pkg / f"{m}.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                parts = node.module.split(".")
                if parts[0] == name and len(parts) > 1 and parts[1] in mods:
                    g[m].add(parts[1])
    return g


def cycles(g: dict[str, set[str]]) -> list[list[str]]:
    found, path, state = [], [], {}

    def visit(m: str) -> None:
        state[m] = "on path"
        path.append(m)
        for n in sorted(g[m]):
            if state.get(n) == "on path":
                found.append(path[path.index(n) :] + [n])
            elif n not in state:
                visit(n)
        path.pop()
        state[m] = "done"

    for m in sorted(g):
        if m not in state:
            visit(m)
    return found


def main(pkg: Path) -> None:
    g = graph(pkg)
    fan_in = {m: sum(m in deps for deps in g.values()) for m in g}
    print(f"{'module':<12}{'Ca':>4}{'Ce':>4}{'I':>6}  imports")
    for m in g:
        ca, ce = fan_in[m], len(g[m])
        inst = ce / (ca + ce) if ca + ce else 0.0
        print(f"{m:<12}{ca:>4}{ce:>4}{inst:>6.2f}  {', '.join(sorted(g[m])) or '-'}")
    cyc = cycles(g)
    print("cycles:", "; ".join(" -> ".join(c) for c in cyc) if cyc else "none")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "src/snackcheck"))
