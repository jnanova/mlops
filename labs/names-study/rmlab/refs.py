"""Check the references of a paper against saved records of the cited works.

    python3 -m rmlab.refs paper/draft.tex paper/draft.bib       check a paper
    python3 -m rmlab.refs --fetch DOI [DOI ...]                 save new records

The records come from OpenAlex (openalex.org) and are kept in data/refs/records.csv, so
that a check needs no network. The program finds formal errors only. Whether a paper
says what it is cited for can be found out in one way: by reading it.
"""
import csv
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path

from . import DATA
from .litsearch import simple

RECORDS = DATA / "refs" / "records.csv"
FIELDS = ("doi", "title", "year", "first_author", "venue", "retracted")


def fetch(doi):
    """The record of one DOI from OpenAlex, or None if it does not know the DOI."""
    try:
        url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(doi)
        with urllib.request.urlopen(url, timeout=30) as answer:
            w = json.load(answer)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    place = (w.get("primary_location") or {}).get("source") or {}
    return dict(doi=doi.lower(), title=w["title"], year=str(w["publication_year"]),
                first_author=w["authorships"][0]["author"]["display_name"],
                venue=place.get("display_name") or "",
                retracted="yes" if w["is_retracted"] else "no")


def records(path=RECORDS):
    with open(path, encoding="utf-8", newline="") as f:
        return {r["doi"].lower(): r for r in csv.DictReader(f)}


def bibtex(text):
    """The entries of a BibTeX file as {key: {field: value}}; simple files only."""
    out = {}
    for m in re.finditer(r"@(\w+)\{([^,\s]+),(.*?)\n\}", text, re.S):
        fields = dict(re.findall(r"(\w+)\s*=\s*\{(.*?)\}\s*(?:,|$)", m[3], re.S))
        out[m[2]] = {"type": m[1].lower(),
                     **{k.lower(): re.sub(r"[{}]", "", v) for k, v in fields.items()}}
    return out


def cited(tex):
    """The keys cited in a LaTeX file, without its comments."""
    tex = re.sub(r"(?<!\\)%.*", "", tex)
    groups = re.findall(r"\\cite[a-z]*\*?(?:\[[^]]*\])*\{([^}]*)\}", tex)
    return {k.strip() for g in groups for k in g.split(",")}


def family(author):
    """The family name of the first author, in both orders of writing."""
    first = author.split(" and ")[0]
    return simple(first.split(",")[0] if "," in first else first.split()[-1])


def check(tex, bib, known):
    """A list of (key, message) for everything that needs a look."""
    entries, used, out = bibtex(bib), cited(tex), []
    for keys, message in ((used - set(entries), "cited, but not in the bibliography"),
                          (set(entries) - used, "in the bibliography, but not cited")):
        out += [(k, message) for k in sorted(keys)]
    for key, e in entries.items():
        r = known.get(e.get("doi", "").lower())
        if r is None:
            why = "its DOI is not in the records" if e.get("doi") else "it has no DOI"
            out.append((key, f"not checked, {why}: look the work up by hand"))
            continue
        title = re.sub(r"(?i)^\W*(retracted|withdrawn)( article)?\W*", "", r["title"])
        same = SequenceMatcher(None, simple(e["title"]), simple(title)).ratio()
        if same < 0.9:
            out.append((key, f"the DOI belongs to another work: {title}"))
            continue
        if e.get("year") != r["year"]:
            out.append((key, f"year {e.get('year')}, but the record has {r['year']}"))
        if family(e["author"]) not in simple(r["first_author"]):
            out.append((key, f"first author {family(e['author'])}, but the record has "
                             f"{r['first_author']}"))
        if r["retracted"] == "yes":
            out.append((key, "this paper has been retracted"))
    return out


def main(args):
    if args[0] == "--fetch":
        known = records() if RECORDS.exists() else {}
        for d in args[1:]:
            record = fetch(d)
            if record is None:
                print("not found:", d)
            else:
                known[d.lower()] = record
        with open(RECORDS, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(known[d] for d in sorted(known))
        print(len(known), "records saved")
        return
    tex, bib = [Path(a).read_text(encoding="utf-8") for a in args]
    found = check(tex, bib, records())
    print(f"{len(cited(tex))} works cited, {len(bibtex(bib))} entries, "
          f"{len(found)} messages")
    for key, message in found:
        print(f"  {key}: {message}")


if __name__ == "__main__":
    main(sys.argv[1:])
