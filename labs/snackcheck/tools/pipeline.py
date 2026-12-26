"""Run the stages of the continuous integration workflow on this computer, in order, and
stop at the first that fails, as the pipeline does (Lecture 38).

    python3 tools/pipeline.py [--skip NAME ...] [WORKFLOW]
        default workflow: .github/workflows/ci.yml

It reads the steps of the workflow that have a name and a `run:` command (a step that
uses an action, such as actions/checkout, is GitHub's own and is left out) and runs each
command with bash in the current folder; a command that starts with `python ` is run
with the Python that runs this tool. For a stage that fails, it prints the command, the
tests that failed (if pytest names them) and the last lines of the output. Only the
simple form of YAML used in ci.yml is read.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


def steps(text: str) -> list[tuple[str, list[str]]]:
    """(name, commands) of each named step with a run: command, in order."""
    out: list[tuple[str, list[str]]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("- name:"):
            name = s.split(":", 1)[1].strip()
            j, cmds = i + 1, []
            while j < len(lines) and not lines[j].strip().startswith("- "):
                t = lines[j].strip()
                if t == "run: |":  # a block: the more indented lines that follow
                    indent = len(lines[j]) - len(lines[j].lstrip())
                    j += 1
                    while j < len(lines) and (
                        len(lines[j]) - len(lines[j].lstrip()) > indent
                    ):
                        cmds.append(lines[j].strip())
                        j += 1
                    continue
                if t.startswith("run:"):
                    cmds.append(t.split(":", 1)[1].strip())
                j += 1
            if cmds:
                out.append((name, cmds))
            i = j
        else:
            i += 1
    return out


def main(argv: list[str]) -> int:
    skip: set[str] = set()
    rest: list[str] = []
    args = iter(argv)
    for a in args:
        if a == "--skip":
            skip.add(next(args, ""))
        else:
            rest.append(a)
    path = Path(rest[0] if rest else ".github/workflows/ci.yml")
    start = time.perf_counter()
    for name, cmds in steps(path.read_text(encoding="utf-8")):
        if name in skip:
            print(f"skip  {name}")
            continue
        t0 = time.perf_counter()
        for cmd in cmds:
            if cmd.startswith("python "):
                cmd = f'"{sys.executable}" ' + cmd[len("python ") :]
            r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"FAIL  {name}  ({time.perf_counter() - t0:.1f} s)")
                print("  $ " + cmd.replace(f'"{sys.executable}"', "python"))
                out = (r.stdout + r.stderr).strip().splitlines()
                tests = [x.split(" - ")[0] for x in out if x.startswith("FAILED ")]
                for line in tests[:5] + out[-1:] if tests else out[-2:]:
                    print("  " + line[:84])
                print(f"pipeline failed after {time.perf_counter() - start:.1f} s")
                return 1
        print(f"pass  {name}  ({time.perf_counter() - t0:.1f} s)")
    print(f"pipeline passed in {time.perf_counter() - start:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
