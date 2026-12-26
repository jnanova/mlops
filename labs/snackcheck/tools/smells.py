"""Finds 'smells' in requirements written in English: words and forms that often make a
requirement vague, untestable or more than one requirement (Lecture 8).

    python3 tools/smells.py FILE     (one requirement a line; prints the smells)

A smell is a reason to look again, not proof of a fault: "fast" is vague in "The page
shall load fast" and harmless in "breakfast".
"""

from __future__ import annotations

import re
import sys

RULES = [
    (
        "vague word",
        r"\b(fast|quick(ly)?|easy|easily|user-friendly|simple|efficient(ly)?"
        r"|adequate|appropriate|flexible|robust|minimal|several|some)\b",
    ),
    ("loophole", r"\b(if possible|as far as possible|where appropriate|as needed)\b"),
    ("open end", r"\b(etc\.?|and so on|such as)\b"),
    ("and/or", r"\band/or\b"),
    ("weak verb", r"\b(should|may|might|could|can)\b"),
    (
        "comparative without a number",
        r"\b(more|less|better|higher|lower|faster)\b(?![^.]*\d)",
    ),
    ("unclear pronoun", r"^(it|this|they|that)\b"),
    ("passive without an actor", r"\b(be|is|are) \w+ed\b(?! by)"),
    ("to be decided", r"\b(TBD|TBC|to be decided)\b"),
    ("two requirements in one", r"\bshall\b.*\band\b.*\bshall\b"),
]


def smells(text: str) -> list[str]:
    """The names of the smells found in one requirement."""
    return [name for name, pattern in RULES if re.search(pattern, text, re.IGNORECASE)]


def main(path: str) -> int:
    count = 0
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            found = smells(line)
            count += len(found)
            print(f"R{n}: {'; '.join(found) if found else 'no smell'}")
    print(f"{count} smells")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
