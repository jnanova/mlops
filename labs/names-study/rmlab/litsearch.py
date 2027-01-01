"""Duplicates, screening counts and snowballing for a literature search."""
import csv
import re
from collections import Counter

CHARACTERS = (r"charact(er|er-level|er-)?\b.{0,25}(n.?gram|level|embedding|feature|"
              r"\d-?gram)|\bchar\b|char.?n.?gram|sub.?word|sub.?character|morphem"
              r"|syllable")
SHORT = (r"short|nois|misspel|spelling error|typo|tweet|twitter|social|comment|message"
         r"|\bsms\b|smishing|\btitles?\b|\bnames?\b|queries|log ")


def read(path):
    """The rows of a CSV file, as dictionaries."""
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def simple(title):
    """A title in lower case, with every run of other signs as one space."""
    return re.sub(r"[\W_]+", " ", title.lower()).strip()


def merge(records):
    """One record for each work: same id, same DOI or same simple title and year.

    The merged record keeps the first copy and lists all its queries.
    """
    works, seen = [], {}
    for r in records:
        keys = [("id", r["id"]), ("doi", r["doi"].lower()),
                ("title", simple(r["title"]), r["year"])]
        keys = [k for k in keys if k[1]]
        w = next((seen[k] for k in keys if k in seen), None)
        if w is None:
            w = {**r, "query": []}
            works.append(w)
        w["query"].append(r["query"])
        seen.update((k, w) for k in keys)
    return works


def rule(text):
    """Keyword rule: does the text speak of characters AND of short or noisy text?"""
    return all(re.search(p, text, re.I) for p in (CHARACTERS, SHORT))


def snowball(links, start):
    """Works linked to the works of `start` by a citation, most links first.

    `links` holds pairs (citing work, cited work). The result holds pairs (work, links).
    """
    start, count = set(start), Counter()
    for a, b in links:
        if a in start and b not in start:
            count[b] += 1                  # backward: a reference
        elif b in start and a not in start:
            count[a] += 1                  # forward: a citation
    return count.most_common()
