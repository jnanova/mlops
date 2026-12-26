"""Makes a small Git repository with a history of 16 commits, one of which breaks a
test, for practising git bisect (Lecture 5).

    python3 tools/make_history.py DIR

The authors, dates and messages are fixed, so the commit ids are the same on every
computer. Find the first bad commit with:

    cd DIR
    git bisect start HEAD v1.0
    git bisect run python3 -m pytest -q
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

LEVEL = '''def level(value, low, high):
    """LOW if value <= low, HIGH if value > high, MEDIUM otherwise."""
    if value {op} high:
        return "HIGH"
    if value > low:
        return "MEDIUM"
    return "LOW"
'''
TEST = """from levels import level


def test_on_the_upper_boundary_is_medium():
    assert level(22.5, 5.0, 22.5) == "MEDIUM"


def test_above_is_high():
    assert level(22.6, 5.0, 22.5) == "HIGH"
"""
AUTHORS = [
    ("Asha Rao", "asha@example.org"),
    ("Ravi Kumar", "ravi@example.org"),
    ("Meera Iyer", "meera@example.org"),
]
STEPS = [
    "Add level() and its tests",
    "Add README",
    "Describe the thresholds in the README",
    "Add a constant for the sugar limits",
    "Add the salt limits",
    "Add the fat limits",
    "Explain the units in a comment",
    "Add the limits for drinks",
    "Fix a typo in the README",
    "Tidy level()",  # commit 10: the regression
    "Add a changelog",
    "Add the saturated fat limits",
    "Note the source of the thresholds",
    "Add a contributors file",
    "Update the changelog",
    "Add a licence file",
]


def git(repo: Path, *args: str, when: int = 0, who: int = 0) -> str:
    name, mail = AUTHORS[who % len(AUTHORS)]
    date = f"2026-07-{1 + when // 8:02d}T{9 + when % 8:02d}:00:00+05:30"
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": name,
        "GIT_AUTHOR_EMAIL": mail,
        "GIT_COMMITTER_NAME": name,
        "GIT_COMMITTER_EMAIL": mail,
        "GIT_AUTHOR_DATE": date,
        "GIT_COMMITTER_DATE": date,
    }
    r = subprocess.run(
        ["git", *args], cwd=repo, env=env, capture_output=True, text=True, check=True
    )
    return r.stdout


def main(repo: Path) -> None:
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    limits = []
    for i, msg in enumerate(STEPS):
        op = ">=" if i >= 9 else ">"
        (repo / "levels.py").write_text(
            LEVEL.format(op=op) + "".join(limits), encoding="utf-8"
        )
        if i == 0:
            (repo / "test_levels.py").write_text(TEST, encoding="utf-8")
        elif i == 9:
            pass  # only the change to level() itself
        elif "limits" in msg or "constant" in msg:
            limits.append(f"\n# {msg.lower()}\nLIMIT_{i} = {i}.0\n")
            (repo / "levels.py").write_text(
                LEVEL.format(op=op) + "".join(limits), encoding="utf-8"
            )
        else:
            with open(repo / "NOTES.md", "a", encoding="utf-8") as f:
                f.write(f"- {msg}\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", msg, when=i, who=i)
        if i == 0:
            git(repo, "tag", "v1.0", when=i, who=i)
    print(git(repo, "log", "--oneline").rstrip())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
